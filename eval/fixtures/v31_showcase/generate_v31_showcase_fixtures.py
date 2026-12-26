"""Generate 100% synthetic ATON-RAG v3.1 Showcase fixture packs.

Static text/CSV/MD/JSON files committed under `eval/fixtures/v31_showcase/`:
  - Pack B: `정보보안_사고대응_및_원격근무_규정.md` + `policy_manifest.json` (0-number clause KG)
  - Pack C: `plant_production.csv` (60 rows) + `plant_capacity.csv` (60 rows) + `join_manifest.json`
  - Pack D: `exec_board_memo.md` (ACL `finance_exec` + synthetic PII for masking demo)
  - Combined: `v31_showcase_manifest.json` (portable relative paths for `v31_showcase` tenant)

Ephemeral binary/encoding test files (Pack A — zero binary bloat or `.pptx` files in git):
  - `generate_universal_format_pack(target_dir)` builds CP949 CSV, JSON, JSONL, HWPX, EML,
    traversal-guarded ZIP, stdlib OOXML PPTX (chart XML + alt-text), and TSV `.xls` inside `target_dir`.
"""

from __future__ import annotations

import csv
import json
import zipfile
from pathlib import Path
from typing import Any

POLICY_DOC_NAME = "정보보안_사고대응_및_원격근무_규정.md"
PROD_CSV_NAME = "plant_production.csv"
CAP_CSV_NAME = "plant_capacity.csv"
BOARD_MEMO_NAME = "exec_board_memo.md"

POLICY_MD_CONTENT = """# 정보보안 사고 대응 및 원격근무 규정

## 제1조 보안사고 보고 의무
모든 임직원은 보안사고 발생 시 2시간 이내에 SOC 보안관제센터에 즉시 보고해야 한다.
단, 경미한 스팸 메일 수신의 경우 예외로 하며 일일 요약 리포트로 갈음한다.

## 제2조 원격근무 접속 통제
외부 원격근무자는 사내망 접속 시 반드시 MFA 인증과 VPN을 활성화해야 한다.
다만, 오프라인 현장 점검 인력은 사전 보안 책임자 승인 시 예외 적용된다.

## 제3조 분실 단말기 원격 초기화
업무용 노트북 또는 모바일 단말기를 분실한 경우 즉시 IT 보안팀에 신고하고 원격 초기화를 요청해야 한다.
예외적으로 사내 보안 구역 내 일시 보관이 확인된 경우 관리자 확인 후 초기화를 유예할 수 있다.
"""

BOARD_MEMO_CONTENT = """# 이사회 비공개 운영 메모 (Executive Restricted)

- 안건: 2026년 2분기 북미 거점 투자 심의 및 보안 점검
- 담당 임원 연락처: 010-2345-6789 / 이메일: cfo@example.com
- 법인카드 정산 확인 번호: 4532-1111-2222-3333
- 식별 참고 번호(가상 합성 데이터): 900101-1234567
- 심의 요약: 북미 인증 절차 지연 가능성을 반영해 분할 집행 조건을 유지하고, 월간 보안 감사 보고서를 이사회 직속으로 상정한다.
"""


def _write_csv(path: Path, headers: list[str], rows: list[list[Any]]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)


def generate_v31_showcase_fixtures(out_dir: str | Path | None = None) -> dict[str, Path]:
    """Generate static portable text/CSV/MD/JSON fixtures for the `v31_showcase` tenant."""
    dest = Path(out_dir) if out_dir else Path(__file__).resolve().parent
    dest.mkdir(parents=True, exist_ok=True)

    # Pack B: Qualitative non-numeric policy doc
    policy_path = dest / POLICY_DOC_NAME
    policy_path.write_text(POLICY_MD_CONTENT, encoding="utf-8")

    policy_manifest = dest / "policy_manifest.json"
    policy_manifest.write_text(
        json.dumps(
            {
                "agent_id": "policy_cold_start",
                "files": [
                    {
                        "local_path": POLICY_DOC_NAME,
                        "rel_path": POLICY_DOC_NAME,
                        "tags": ["policy", "security", "qualitative"],
                    }
                ],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    # Pack C: Two distinct-schema 60-row CSV tables sharing `plant` key (triggers APathTableMeta + auto-join)
    plants = ["Plant-A", "Plant-B", "Plant-C", "Plant-D", "Plant-E"]
    months = [f"2026-{m:02d}" for m in range(1, 13)]

    prod_rows: list[list[Any]] = []
    cap_rows: list[list[Any]] = []
    for p_idx, plant in enumerate(plants):
        base_out = 180.0 + p_idx * 25.0
        base_cap = 220.0 + p_idx * 30.0
        base_yield = 92.5 - (1.8 if p_idx == 2 else 0.0) + p_idx * 0.4
        target_util = 86.0 + p_idx * 1.5
        for m_idx, month in enumerate(months):
            prod_rows.append(
                [
                    plant,
                    month,
                    round(base_out + m_idx * 2.5, 1),
                    round(min(98.5, base_yield + (m_idx % 3) * 0.3), 1),
                ]
            )
            cap_rows.append(
                [
                    plant,
                    round(base_cap + (m_idx % 4) * 5.0, 1),
                    round(target_util + (m_idx % 2) * 0.5, 1),
                ]
            )

    prod_path = dest / PROD_CSV_NAME
    cap_path = dest / CAP_CSV_NAME
    _write_csv(prod_path, ["plant", "month", "output_mwh", "yield_pct"], prod_rows)
    _write_csv(cap_path, ["plant", "cap_mwh", "util_target_pct"], cap_rows)

    join_manifest = dest / "join_manifest.json"
    join_manifest.write_text(
        json.dumps(
            {
                "agent_id": "join_showcase",
                "files": [
                    {
                        "local_path": PROD_CSV_NAME,
                        "rel_path": PROD_CSV_NAME,
                        "tags": ["tabular", "production"],
                    },
                    {
                        "local_path": CAP_CSV_NAME,
                        "rel_path": CAP_CSV_NAME,
                        "tags": ["tabular", "capacity"],
                    },
                ],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    # Pack D: Executive restricted ACL + synthetic PII memo
    memo_path = dest / BOARD_MEMO_NAME
    memo_path.write_text(BOARD_MEMO_CONTENT, encoding="utf-8")

    # Combined tenant manifest for `v31_showcase`
    combined_manifest = dest / "v31_showcase_manifest.json"
    combined_manifest.write_text(
        json.dumps(
            {
                "agent_id": "v31_showcase",
                "files": [
                    {
                        "local_path": POLICY_DOC_NAME,
                        "rel_path": POLICY_DOC_NAME,
                        "tags": ["policy", "security", "qualitative"],
                        "acl_groups": [],
                    },
                    {
                        "local_path": PROD_CSV_NAME,
                        "rel_path": PROD_CSV_NAME,
                        "tags": ["tabular", "production"],
                        "acl_groups": [],
                    },
                    {
                        "local_path": CAP_CSV_NAME,
                        "rel_path": CAP_CSV_NAME,
                        "tags": ["tabular", "capacity"],
                        "acl_groups": [],
                    },
                    {
                        "local_path": BOARD_MEMO_NAME,
                        "rel_path": BOARD_MEMO_NAME,
                        "tags": ["executive", "restricted", "pii_demo"],
                        "acl_groups": ["finance_exec"],
                    },
                ],
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    return {
        "policy_md": policy_path,
        "policy_manifest": policy_manifest,
        "prod_csv": prod_path,
        "cap_csv": cap_path,
        "join_manifest": join_manifest,
        "board_memo": memo_path,
        "manifest": combined_manifest,
    }


def generate_universal_format_pack(target_dir: str | Path) -> list[dict[str, Any]]:
    """Build Pack A (7 universal file formats) inside an ephemeral directory (no binary bloat in git)."""
    dest = Path(target_dir)
    dest.mkdir(parents=True, exist_ok=True)
    specs: list[dict[str, Any]] = []

    # 1. CP949 CSV
    cp949_path = dest / "부서별_출하계획_cp949.csv"
    cp949_text = "공장,월,출하목표_MWh\n부산공장,2026-04,520\n대구공장,2026-04,310\n"
    cp949_path.write_bytes(cp949_text.encode("cp949"))
    specs.append(
        {
            "format": "CSV (CP949/EUC-KR)",
            "path": cp949_path,
            "input_preview": "인코딩: cp949 바이너리 → 공장,월,출하목표_MWh / 부산공장 520 · 대구공장 310",
            "security_note": "자동 인코딩 감지 체인(utf-8-sig → utf-8 → cp949 → euc-kr → latin-1)으로 한글 깨짐 방지",
        }
    )

    # 2. Structured JSON & JSONL
    json_path = dest / "품질지표_스냅샷.json"
    json_obj = {
        "quarter": "2026Q1",
        "site": "Plant-B",
        "margin_pct": 12.5,
        "audit_status": "verified",
    }
    json_path.write_text(json.dumps(json_obj, ensure_ascii=False, indent=2), encoding="utf-8")
    specs.append(
        {
            "format": "JSON",
            "path": json_path,
            "input_preview": json.dumps(json_obj, ensure_ascii=False),
            "security_note": "중첩 키-값 구조를 평탄화해 정형 블록/텍스트로 무손실 적재",
        }
    )

    jsonl_path = dest / "라인이벤트.jsonl"
    jsonl_raw = (
        '{"site": "Plant-A", "line": "L1", "yield_pct": 94.8}\n'
        '{"site": "Plant-C", "line": "L2", "yield_pct": 89.2}\n'
    )
    jsonl_path.write_text(jsonl_raw, encoding="utf-8")
    specs.append(
        {
            "format": "JSONL",
            "path": jsonl_path,
            "input_preview": jsonl_raw.strip(),
            "security_note": "행 단위 스트리밍 레코드를 표 블록으로 구조화",
        }
    )

    # 3. HWPX (standard Korean Hancom OOXML ZIP)
    hwpx_path = dest / "설비점검_공문.hwpx"
    hwpx_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<hs:sec xmlns:hs="http://www.hancom.co.kr/hwpml/2011/section" '
        'xmlns:hp="http://www.hancom.co.kr/hwpml/2011/paragraph">'
        "<hp:p><hp:run><hp:t>정기 설비 점검 완료 후 24시간 이내 점검표를 등록해야 합니다.</hp:t></hp:run></hp:p>"
        "</hs:sec>"
    )
    with zipfile.ZipFile(hwpx_path, "w") as zf:
        zf.writestr("Contents/section0.xml", hwpx_xml)
    specs.append(
        {
            "format": "HWPX (한글 문서)",
            "path": hwpx_path,
            "input_preview": "Contents/section0.xml (HWPML XML ZIP 컨테이너)",
            "security_note": "외부 한컴 바이너리 없이 순수 stdlib ZIP + XML 파싱",
        }
    )

    # 4. EML email
    eml_path = dest / "감사팀_긴급통보.eml"
    eml_raw = (
        "From: audit@example.com\n"
        "To: ops@example.com\n"
        "Subject: 2026Q1 Quarterly Audit Notice\n"
        "Content-Type: text/plain; charset=utf-8\n\n"
        "모든 분기 실적 검증 마감은 금요일 오후 6시까지입니다.\n"
    )
    eml_path.write_text(eml_raw, encoding="utf-8")
    specs.append(
        {
            "format": "EML (이메일)",
            "path": eml_path,
            "input_preview": "Subject: 2026Q1 Quarterly Audit Notice (From: audit@example.com)",
            "security_note": "헤더(From/To/Subject)와 본문을 분리 추출해 출처 추적 유지",
        }
    )

    # 5. ZIP container with path-traversal entry rejected
    zip_path = dest / "부록_묶음.zip"
    with zipfile.ZipFile(zip_path, "w") as zf:
        zf.writestr("appendix_note.txt", "정상 부록 문서: 2026Q2 설비 보전 체크리스트 승인 완료")
        zf.writestr("../evil.txt", "BLOCKED_PATH_TRAVERSAL_PAYLOAD")
    specs.append(
        {
            "format": "ZIP 컨테이너 (경로탈출 방어)",
            "path": zip_path,
            "input_preview": "멤버 2건: appendix_note.txt (정상) + ../evil.txt (악성 경로 탈출 시도)",
            "security_note": "경로 탈출(../) 자동 차단 · depth ≤ 1 · max 25 멤버 가드 적용",
        }
    )

    # 6. PPTX OOXML chart XML + alt-text (ephemeral in tmp_dir only)
    pptx_path = dest / "출하차트_요약.pptx"
    with zipfile.ZipFile(pptx_path, "w") as zf:
        zf.writestr(
            "ppt/slides/slide1.xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
            'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            "<p:cSld><p:spTree><p:sp>"
            '<p:nvSpPr><p:cNvPr id="1" name="ChartShape" descr="분기별 출하량 막대 차트"/>'
            "<p:cNvSpPr/><p:nvPr/></p:nvSpPr>"
            "<p:txBody><a:bodyPr/><a:p><a:r><a:t>Shipment Chart Summary</a:t></a:r></a:p></p:txBody>"
            "</p:sp></p:spTree></p:cSld></p:sld>",
        )
        zf.writestr(
            "ppt/charts/chart1.xml",
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<c:chartSpace xmlns:c="http://schemas.openxmlformats.org/drawingml/2006/chart">'
            "<c:chart><c:plotArea><c:barChart><c:ser><c:tx><c:v>QuarterlyShipmentMWh</c:v></c:tx>"
            "<c:val><c:numCache><c:pt><c:v>7420</c:v></c:pt></c:numCache></c:val>"
            "</c:ser></c:barChart></c:plotArea></c:chart></c:chartSpace>",
        )
    specs.append(
        {
            "format": "PPTX (Chart XML + alt-text)",
            "path": pptx_path,
            "input_preview": "slide1.xml descr='분기별 출하량 막대 차트' + chart1.xml (QuarterlyShipmentMWh=7420)",
            "security_note": "Vision 모델 없이 OOXML 차트 데이터·대체텍스트 직접 추출",
        }
    )

    # 7. Legacy XLS (TSV/HTML rescue fallback)
    xls_path = dest / "지역별_집계_구양식.xls"
    xls_path.write_text("지역\t출하량\n수도권\t1450\n영남권\t980\n", encoding="utf-8")
    specs.append(
        {
            "format": "XLS (구형 엑셀 폴백)",
            "path": xls_path,
            "input_preview": "지역\\t출하량 / 수도권 1450 · 영남권 980 (TSV 위장 .xls)",
            "security_note": "xlrd → HTML/TSV 스니핑 → UTF-16LE 구조 폴백 체인",
        }
    )

    return specs


if __name__ == "__main__":
    out = generate_v31_showcase_fixtures()
    for k, p in out.items():
        print(f"Generated {k}: {p}")
