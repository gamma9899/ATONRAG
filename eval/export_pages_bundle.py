"""Export real ATON-RAG NeoVolt batch pipeline outputs into static GitHub Pages bundle.

Generates:
    - docs/data/neovolt_runtime_bundle.json
    - docs/data/neovolt_runtime_bundle.js (window.ATON_RUNTIME_BUNDLE = ...)
"""

from __future__ import annotations

import csv
import json
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from doc_normalize_tool.normalize import normalize_file  # noqa: E402
from doc_ontology_tool.graph_store import OntologyStore  # noqa: E402

from eval.batch_ingest import run_dual_track_ingest  # noqa: E402
from eval.fixtures.neovolt.generate_neovolt_fixtures import generate_neovolt_fixtures  # noqa: E402

TOOL_REGISTRY_CATALOG: list[dict[str, str]] = [
    {
        "tool_id": "OntologyExpandTool",
        "trigger": "2차 온톨로지 빌드 완료 시 기본 등록",
        "role": "질의 핵심 키워드 추출 → 파생어 전개 및 N-hop 온톨로지 그래프 탐색",
    },
    {
        "tool_id": "APathFactTool",
        "trigger": "A 경로 JSON(key:value+exp) 적재 시 등록",
        "role": "정형 팩트 조회 및 `supersedes` 기반 확정본 우선·잠정치 배제",
    },
    {
        "tool_id": "BPathRagTool",
        "trigger": "B 경로 IndexDB 색인 시 등록",
        "role": "BM25 + 벡터 하이브리드 검색으로 원인·배경 서술 청크 수집",
    },
    {
        "tool_id": "TabularQueryTool",
        "trigger": "50행 초과 대용량 테이블(`table_meta`) 감지 시 등록",
        "role": "CSV / SQLite RDB 대상 Read-Only 실시간 조건 필터링 및 분기/기간 집계",
    },
    {
        "tool_id": "CrossCheckTool",
        "trigger": "파이프라인 검증 규칙 로드 시 활성화",
        "role": "B 경로 서술 ↔ A 경로 확정 수치 대조 검증 및 `derive.OPS` 무LLM 연산",
    },
    {
        "tool_id": "FileInspectTool",
        "trigger": "정규화 원문 미러(`normalized_docs/`) 생성 시 등록",
        "role": "온톨로지 검증 문서 원문 정독(`grounded_read`) & 미등록 롱테일 폴백 Grep",
    },
]


def export_bundle(out_dir: Path | str | None = None) -> dict[str, Path]:
    """Run real batch ingest on NeoVolt fixtures and export static JSON/JS bundle."""
    dest_dir = Path(out_dir) if out_dir else (REPO_ROOT / "docs" / "data")
    dest_dir.mkdir(parents=True, exist_ok=True)

    pipeline_path = REPO_ROOT / "playbooks" / "neovolt.pipeline.yaml"
    playbook_cfg = yaml.safe_load(pipeline_path.read_text(encoding="utf-8")) or {}

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        files = generate_neovolt_fixtures(tmp_path / "neovolt_fixtures")
        summary = run_dual_track_ingest(
            agent_id="neovolt",
            manifest_path=files["manifest"],
            golden_set_path=files["golden_set"],
            pipeline_path=pipeline_path,
            cache_dir=tmp_path / "cache",
            output_dir=tmp_path / "v2_out",
        )

        # 1. Load A-path facts and tables
        a_path_data = json.loads(Path(summary["a_path_file"]).read_text(encoding="utf-8"))
        a_facts = a_path_data.get("a_facts", [])
        a_tables = a_path_data.get("a_tables", [])

        # 2. Load full OntologyStore graph
        ont_store = OntologyStore(summary["ontology_db_path"])
        try:
            ontology_graph = ont_store.to_graph_dict()
        finally:
            ont_store.close()

        # 3. Load B-path chunks from IndexDB
        b_chunks: list[dict[str, Any]] = []
        idx_conn = sqlite3.connect(summary["index_db_path"])
        idx_conn.row_factory = sqlite3.Row
        try:
            rows = idx_conn.execute(
                "SELECT chunk_id, source_path, source_tag, text, loc, linked_a_nodes, page FROM prose_chunks"
            ).fetchall()
            for r in rows:
                linked = []
                try:
                    linked = json.loads(r["linked_a_nodes"] or "[]")
                except json.JSONDecodeError:
                    linked = []
                b_chunks.append(
                    {
                        "chunk_id": r["chunk_id"],
                        "source_doc": Path(r["source_path"]).name,
                        "loc": r["loc"] or "",
                        "text": r["text"],
                        "page": r["page"],
                        "linked_a_nodes": linked,
                    }
                )
        finally:
            idx_conn.close()

        # 4. Load full 120-row CSV production table for real client-side TabularQueryTool
        tabular_rows: list[dict[str, Any]] = []
        with open(files["csv"], encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                tabular_rows.append(
                    {
                        "month": row["month"],
                        "plant": row["plant"],
                        "line_id": row["line_id"],
                        "output_mwh": float(row["output_mwh"]),
                        "yield_pct": float(row["yield_pct"]),
                        "defect_rate_pct": float(row["defect_rate_pct"]),
                    }
                )

        # 5. Load Golden Set JSON & raw file normalized previews
        golden_set = json.loads(files["golden_set"].read_text(encoding="utf-8"))
        raw_sources = {
            "pptx": {
                "filename": files["pptx"].name,
                "kind": "확정 보고서 (PPTX v3)",
                "note": "최신 확정 매출(4,250억) & 영업이익(340억) & 당기순이익(255억) 표와 요약 코멘트가 혼재",
                "blocks": normalize_file(files["pptx"], cache_dir=tmp_path / "cache"),
            },
            "pptx_draft": {
                "filename": files["pptx_draft"].name,
                "kind": "초안 보고서 (PPTX v1)",
                "note": "마감 전 초안 수치(매출 4,180억, 영업익 370억) — v3 확정본의 supersedes 엣지로 자동 배제됨",
                "blocks": normalize_file(files["pptx_draft"], cache_dir=tmp_path / "cache"),
            },
            "xlsx": {
                "filename": files["xlsx"].name,
                "kind": "임시 스프레드시트 (XLSX)",
                "note": "영업이익이 누락되고 매출액이 잠정치(4,120억)로 남아 있는 미갱신 임시 엑셀 (3-Way 충돌 대상)",
                "blocks": normalize_file(files["xlsx"], cache_dir=tmp_path / "cache"),
            },
            "docx_pdf": {
                "filename": f"{files['docx'].name} / {files['pdf'].name}",
                "kind": "원가 분석 노트 (DOCX / PDF)",
                "note": "리튬 단가 +18.0% 표와 울산2공장 초기 가동 수율 저하(84.5%) 원인이 담긴 이슈 문서",
                "blocks": normalize_file(files["docx"], cache_dir=tmp_path / "cache"),
            },
            "docx_strategy": {
                "filename": files["docx_strategy"].name,
                "kind": "2분기 전략 회의록 (DOCX)",
                "note": (
                    "2Q 매출 가이던스(4,600억), 목표 영업이익률(10.5%), "
                    "울산2공장 목표수율(91.0%), CAPEX(3,800억), ApexAuto 리스크"
                ),
                "blocks": normalize_file(files["docx_strategy"], cache_dir=tmp_path / "cache"),
            },
            "xlsx_orders": {
                "filename": files["xlsx_orders"].name,
                "kind": "수주 파이프라인 트래커 (XLSX)",
                "note": (
                    "영업팀 독자 양식: 북미 ApexAuto(12,000억 협의지연), "
                    "유럽 EuroGrid(4,500억 확정), K-Energy(2,800억)"
                ),
                "blocks": normalize_file(files["xlsx_orders"], cache_dir=tmp_path / "cache"),
            },
            "csv_sqlite": {
                "filename": f"{files['csv'].name} / {files['sqlite'].name}",
                "kind": "대용량 테이블 / RDB (120행)",
                "note": "50행 초과로 인해 table_meta + TabularQueryTool 대상으로 등록된 3개 공장 월별 생산실적 데이터",
                "row_count": len(tabular_rows),
                "columns": ["month", "plant", "line_id", "output_mwh", "yield_pct", "defect_rate_pct"],
            },
            "golden_set": {
                "filename": files["golden_set"].name,
                "kind": "불완전 골든셋 (JSON)",
                "note": "4건 중 2건은 질문만 있고 경로/모범답안이 누락된 현업 불완전 골든셋 시나리오",
                "entries": golden_set,
            },
        }

        # 6. Export normalized_docs mirrors + OGDA Data Caveats
        superseded_source_docs = summary.get("ontology", {}).get("superseded_source_docs", [])
        data_caveats = summary.get("ontology", {}).get("data_caveats", [])
        norm_docs_map: dict[str, dict[str, Any]] = {}
        norm_dir = Path(summary.get("normalized_docs_dir", ""))
        if norm_dir.is_dir():
            for md_file in sorted(norm_dir.glob("*.md")):
                src_doc = md_file.name[:-3] if md_file.name.endswith(".md") else md_file.name
                norm_docs_map[src_doc] = {
                    "lines": md_file.read_text(encoding="utf-8").splitlines(),
                    "is_superseded": src_doc in superseded_source_docs,
                }

        superseded_edges = [e for e in ontology_graph.get("edges", []) if e.get("relation") == "supersedes"]
        bundle = {
            "agent_id": "neovolt",
            "entity": playbook_cfg.get("entity", "네오볼트"),
            "playbook": {
                "concept_expansions": playbook_cfg.get("concept_expansions", {}),
                "aliases": playbook_cfg.get("aliases", {}),
                "causal_hints": playbook_cfg.get("causal_hints", []),
            },
            "tool_registry": TOOL_REGISTRY_CATALOG,
            "a_facts": a_facts,
            "a_tables": a_tables,
            "b_chunks": b_chunks,
            "ontology": ontology_graph,
            "tabular_rows": tabular_rows,
            "golden_set": golden_set,
            "raw_sources": raw_sources,
            "normalized_docs": norm_docs_map,
            "data_caveats": data_caveats,
            "superseded_source_docs": superseded_source_docs,
            "batch_summary": {
                "raw_files_count": 9,
                "a_facts_count": len(a_facts),
                "a_tables_count": len(a_tables),
                "b_chunks_count": len(b_chunks),
                "nodes_count": len(ontology_graph.get("nodes", [])),
                "edges_count": len(ontology_graph.get("edges", [])),
                "supersedes_count": len(superseded_edges),
                "tabular_rows_count": len(tabular_rows),
                "normalized_docs_count": len(norm_docs_map),
                "caveats_count": len(data_caveats),
                "tools_registered": len(TOOL_REGISTRY_CATALOG),
            },
        }

    json_path = dest_dir / "neovolt_runtime_bundle.json"
    js_path = dest_dir / "neovolt_runtime_bundle.js"
    json_text = json.dumps(bundle, ensure_ascii=False, indent=2)
    json_path.write_text(json_text, encoding="utf-8")
    js_path.write_text(f"window.ATON_RUNTIME_BUNDLE = {json_text};\n", encoding="utf-8")

    return {"json": json_path, "js": js_path}


if __name__ == "__main__":
    paths = export_bundle()
    for k, p in paths.items():
        print(f"Exported {k}: {p} ({p.stat().st_size} bytes)")
