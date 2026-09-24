"""Batch ingest — executes corpus ingestion, normalization, and quality classification.

§3.2: 12-step ingest flow per manifest entry.
§3.3: Per-file ingest classification (pdf_normalized_grid, pdf_fallback, etc.) + structural QA.
§5.2: Ingest status written to ingest_quality_{agent_id}.json.
§18.2 Row C Gate: strict=1 exits 0 when valid, exits 1 on fallback or structural QA failure.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any

from doc_normalize_tool.normalize import normalize_file
from parse_harness.parse_client import parse_pdf_to_dir

logger = logging.getLogger(__name__)

PERIOD_PATTERNS = [
    r"\d{4}[qQ]\d+",
    r"\d{4}[-/.]\d{1,2}",
    r"\d{4}년",
    r"\d+분기",
    r"qoq",
    r"yoy",
    r"전년",
    r"전분기",
    r"당기",
    r"전기",
    r"quarter",
    r"period",
]


def grid_has_period_headers(grid: dict[str, Any]) -> bool:
    """Check if grid headers contain recognizable financial/period identifiers (§3.3)."""
    headers = grid.get("headers", [])
    for h in headers:
        h_lower = str(h).lower()
        if any(re.search(p, h_lower) for p in PERIOD_PATTERNS):
            return True
    return False


def needs_structural_check(tags: list[str], ext: str, n_grid: int) -> bool:
    """Determine if a file needs structural period header QA (§3.3)."""
    if "authoritative_structured" in tags and ext == ".pdf" and n_grid > 0:
        return True
    return False


def classify_file_ingest(
    ext: str,
    parsed_dir: Path | None,
    blocks: list[dict[str, Any]],
) -> str:
    """Classify file ingestion status (§3.3).

    Returns one of:
        - pdf_normalized_grid
        - pdf_normalized_text
        - pdf_fallback
        - pdf_text_only
        - native_grid
        - native_text
        - empty / error
    """
    if not blocks:
        return "empty"

    n_grid = sum(1 for b in blocks if b.get("type") == "grid")
    n_text = sum(1 for b in blocks if b.get("type") == "text")

    if ext == ".pdf":
        if parsed_dir and parsed_dir.exists():
            return "pdf_normalized_grid" if n_grid > 0 else "pdf_normalized_text"
        if n_grid == 0 and n_text > 0:
            return "pdf_text_only"
        return "pdf_fallback"

    if ext in (".xlsx", ".xls", ".csv", ".tsv"):
        return "native_grid" if n_grid > 0 else "native_text"

    return "native_text" if n_text > 0 else "native_grid"


def run_batch_ingest(
    agent_id: str,
    *,
    manifest_data: dict[str, Any] | None = None,
    manifest_path: str | Path | None = None,
    cache_dir: str | Path = ".cache/normalize",
    output_dir: str | Path = "eval",
    index_db: Any = None,
    strict: bool = False,
) -> dict[str, Any]:
    """Run batch ingest for an agent (§3.2 / §5.2).

    Args:
        agent_id: Identifier of the agent/tenant.
        manifest_data: Manifest dict with 'files' list.
        manifest_path: Path to manifest.json file.
        cache_dir: Base cache directory.
        output_dir: Directory to write ingest_quality_{agent_id}.json.
        index_db: Optional IndexDB instance to index prose.
        strict: If True (or CORPUS_SYNC_STRICT=1), validate failure conditions.

    Returns:
        Summary dict of ingest quality.
    """
    strict_mode = strict or (os.environ.get("CORPUS_SYNC_STRICT", "0") == "1")

    if manifest_data is None and manifest_path is not None:
        p = Path(manifest_path)
        if p.exists():
            manifest_data = json.loads(p.read_text(encoding="utf-8"))
        else:
            manifest_data = {"agent_id": agent_id, "files": []}
    elif manifest_data is None:
        manifest_data = {"agent_id": agent_id, "files": []}

    files = manifest_data.get("files", [])
    file_records: list[dict[str, Any]] = []
    classification_counts: dict[str, int] = {}
    has_critical_failure = False

    c_dir = Path(cache_dir)
    c_dir.mkdir(parents=True, exist_ok=True)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    for entry in files:
        rel_path = entry.get("rel_path", "")
        local_path = entry.get("local_path", "")
        tags = entry.get("tags", [])

        f_path = Path(local_path) if local_path else Path(rel_path)
        ext = f_path.suffix.lower()

        parsed_dir = None
        # PDF handling: pre-parse to parsed_dir if PDF (§3.2)
        if ext == ".pdf" and f_path.exists():
            pdf_parsed_dir = c_dir / "parsed" / f_path.stem
            try:
                parse_pdf_to_dir(f_path, pdf_parsed_dir)
                parsed_dir = pdf_parsed_dir
            except Exception as e:
                logger.warning("Parse harness failed for %s: %s", f_path, e)

        # Normalize file (cache-first)
        blocks = normalize_file(
            f_path,
            cache_dir=c_dir,
            tags=tags,
            parsed_dir=str(parsed_dir) if parsed_dir else None,
        )

        n_grid = sum(1 for b in blocks if b.get("type") == "grid")
        n_text = sum(1 for b in blocks if b.get("type") == "text")

        status = classify_file_ingest(ext, parsed_dir, blocks)
        classification_counts[status] = classification_counts.get(status, 0) + 1

        # Structural QA check
        structural_pass = True
        if needs_structural_check(tags, ext, n_grid):
            # Verify grid has period headers
            grid_blocks = [b for b in blocks if b.get("type") == "grid"]
            structural_pass = any(grid_has_period_headers(g) for g in grid_blocks)

        if not structural_pass:
            status = "incomplete"
            classification_counts["incomplete"] = classification_counts.get("incomplete", 0) + 1

        # Index prose if IndexDB available
        if index_db is not None:
            for b in blocks:
                if b.get("type") == "text":
                    cid = b.get("id", f"{f_path.name}_{b.get('page', 0)}")
                    text = b.get("text", "")
                    if text.strip():
                        index_db.add_prose_chunk(
                            chunk_id=cid,
                            text=text,
                            source_path=str(f_path),
                            source_tag=tags[0] if tags else "",
                            page=b.get("page"),
                        )

        # Failure detection for strict mode (§3.3)
        if status in ("pdf_fallback", "incomplete", "error", "empty"):
            if "authoritative_structured" in tags or status == "pdf_fallback":
                has_critical_failure = True

        file_records.append({
            "rel_path": rel_path,
            "status": status,
            "n_blocks": len(blocks),
            "n_grid": n_grid,
            "n_text": n_text,
            "structural_pass": structural_pass,
        })

    incomplete_total = classification_counts.get("incomplete", 0) + classification_counts.get("pdf_fallback", 0)
    tenants_failed = 1 if has_critical_failure else 0

    report = {
        "agent_id": agent_id,
        "total_files": len(files),
        "classifications": classification_counts,
        "files": file_records,
        "incomplete_total": incomplete_total,
        "tenants_failed": tenants_failed,
    }

    report_path = out_dir / f"ingest_quality_{agent_id}.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info("Ingest quality report saved to %s", report_path)

    if strict_mode and has_critical_failure:
        logger.error("Strict mode validation failed: critical fallback or structural failure detected.")
        raise SystemExit(1)

    return report


def main() -> None:
    """CLI entry point for batch ingest."""
    parser = argparse.ArgumentParser(description="Run batch ingestion and quality classification.")
    parser.add_argument("--agent-id", required=True, help="Agent/tenant identifier")
    parser.add_argument("--manifest", required=True, help="Path to manifest JSON")
    parser.add_argument("--strict", action="store_true", help="Enforce CORPUS_SYNC_STRICT=1")
    parser.add_argument("--cache-dir", default=".cache/normalize", help="Normalize cache directory")
    parser.add_argument("--output-dir", default="eval", help="Report output directory")

    args = parser.parse_args()
    try:
        run_batch_ingest(
            agent_id=args.agent_id,
            manifest_path=args.manifest,
            cache_dir=args.cache_dir,
            output_dir=args.output_dir,
            strict=args.strict,
        )
    except SystemExit as e:
        sys.exit(e.code)


if __name__ == "__main__":
    main()
