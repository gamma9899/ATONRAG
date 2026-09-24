"""Generate synthetic fixtures for demo_corp reference tenant.

Generates:
- demo_authoritative.pdf (official report with authoritative table)
- demo_preview.csv (broker consensus preview)
- demo_transcript.txt (earnings call narrative)
- demo_manifest.json (manifest binding files to agent_id and tags)
"""

from __future__ import annotations

import json
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader, PdfWriter


def generate_fixtures(out_dir: Path | str = "eval/fixtures") -> dict[str, Path]:
    dest = Path(out_dir)
    dest.mkdir(parents=True, exist_ok=True)

    # 1. demo_authoritative.pdf
    pdf_path = dest / "demo_authoritative.pdf"
    writer = PdfWriter()

    # Synthetic single-page PDF containing authoritative financial grid
    pdf_content = """%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>
endobj
4 0 obj
<< /Length 180 >>
stream
BT
/F1 12 Tf
80 720 Td
(DemoCorp 2099Q9 Authoritative Earnings Report) Tj
0 -24 Td
(Item | 2099Q9 | 2099Q8 | QoQ) Tj
0 -20 Td
(Revenue | 1,234 | 1,100 | 12.2%) Tj
0 -20 Td
(Operating Profit | 456 | 400 | 14.0%) Tj
ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000244 00000 n 
0000000476 00000 n 
trailer
<< /Size 6 /Root 1 0 R >>
startxref
555
%%EOF
"""
    single_page = PdfReader(BytesIO(pdf_content.encode("latin-1"))).pages[0]
    writer.add_page(single_page)
    with open(pdf_path, "wb") as f:
        writer.write(f)

    # 2. demo_preview.csv
    csv_path = dest / "demo_preview.csv"
    csv_content = "항목,시장예상,기관수\n예상매출,1,200,15\n"
    csv_path.write_text(csv_content, encoding="utf-8")

    # 3. demo_transcript.txt
    txt_path = dest / "demo_transcript.txt"
    txt_content = (
        "2099Q9 경영진 질의응답 요약:\n"
        "이번 분기 주요 하이라이트는 핵심 부문 매출 성장세 지속과 고부가 가치 사업 비중 확대입니다. "
        "영업이익률 개선은 원가 효율화와 글로벌 시장 점유율 상승에 기인합니다.\n"
    )
    txt_path.write_text(txt_content, encoding="utf-8")

    # 4. demo_manifest.json
    manifest_path = dest / "demo_manifest.json"
    manifest = {
        "agent_id": "demo_corp",
        "files": [
            {
                "rel_path": "authoritative/demo_authoritative.pdf",
                "local_path": str(pdf_path.resolve()),
                "tags": ["authoritative_structured"],
            },
            {
                "rel_path": "previews/demo_preview.csv",
                "local_path": str(csv_path.resolve()),
                "tags": ["third_party_preview"],
            },
            {
                "rel_path": "transcripts/demo_transcript.txt",
                "local_path": str(txt_path.resolve()),
                "tags": ["transcript"],
            },
        ],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "pdf": pdf_path,
        "csv": csv_path,
        "txt": txt_path,
        "manifest": manifest_path,
    }


if __name__ == "__main__":
    generated = generate_fixtures()
    print("Generated fixtures successfully:")
    for k, v in generated.items():
        print(f"  {k}: {v}")
