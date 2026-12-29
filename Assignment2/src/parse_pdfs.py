import json
from pathlib import Path
import pymupdf4llm

# Define our 3 pairs and their PDF files
PAIRS = [
    ("pair_01", "p1_1.pdf", "p1_2.pdf", "pair_01_gl.json"),
    ("pair_02", "p2_1.pdf", "p2_2.pdf", "pair_02_gl.json"),
    ("pair_03", "p3_1.pdf", "p3_2.pdf", "pair_03_gl.json"),
]

ROOT_DIR = Path(".")
OUT_DIR = ROOT_DIR / "data" / "parsed"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def parse_single_pdf(pdf_path: Path, pair_id: str, paper_label: str, title: str) -> dict:
    """Parse a PDF page-by-page into Markdown using pymupdf4llm."""
    page_chunks = pymupdf4llm.to_markdown(str(pdf_path), page_chunks=True)

    pages = []
    for idx, page in enumerate(page_chunks, start=1):
        pages.append({
            "page_num": idx,
            "text": page.get("text", "").strip(),
        })

    return {
        "pair_id": pair_id,
        "paper_label": paper_label,   # "Paper A" or "Paper B"
        "source_file": pdf_path.name,
        "title": title,
        "num_pages": len(pages),
        "pages": pages,
    }


def main():
    print(f"{'File':<22} {'Pages':>6} {'Chars':>10}")
    print("-" * 42)

    for pair_id, pdf_a, pdf_b, gl_file in PAIRS:
        pair_dir = ROOT_DIR / pair_id
        gl_data = json.loads((pair_dir / gl_file).read_text(encoding="utf-8"))

        papers = [
            ("Paper A", "A", pair_dir / pdf_a, gl_data["paper_a"]["title"]),
            ("Paper B", "B", pair_dir / pdf_b, gl_data["paper_b"]["title"]),
        ]

        for paper_label, short_id, pdf_path, title in papers:
            parsed = parse_single_pdf(pdf_path, pair_id, paper_label, title)

            # 1. Save structured JSON (used by our chunker in Step 1B)
            json_out = OUT_DIR / f"{pair_id}_{short_id}.json"
            json_out.write_text(
                json.dumps(parsed, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )

            # 2. Save readable Markdown (for quick manual inspection)
            md_out = OUT_DIR / f"{pair_id}_{short_id}.md"
            md_text = "\n\n".join(
                f"<!-- PAGE {p['page_num']} -->\n{p['text']}" for p in parsed["pages"]
            )
            md_out.write_text(md_text, encoding="utf-8")

            total_chars = sum(len(p["text"]) for p in parsed["pages"])
            print(f"{pair_id}_{short_id} ({pdf_path.name:<8}) {parsed['num_pages']:>6} {total_chars:>10,}")


if __name__ == "__main__":
    main()