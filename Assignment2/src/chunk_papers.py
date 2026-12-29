import json
import re
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter

PARSED_DIR = Path("data/parsed")
OUT_FILE = Path("data/chunks_baseline.jsonl")

# Baseline chunking settings 
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

# Matches Markdown headings like "# Title", "## **V Results**", "#### REFERENCES"
HEADING_RE = re.compile(r"^(#{1,4})\s+(.+)$")
# Matches bold-only standalone section labels like "**Abstract** ..."
ABSTRACT_RE = re.compile(r"^\*\*Abstract\*\*\s*(.*)$", re.IGNORECASE)


def clean_heading(raw: str) -> str:
    """Strip Markdown bold/italic/underline/link markup from a heading."""
    text = re.sub(r"</?u>", "", raw)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.replace("**", "").replace("*", "").replace("_", "")
    return re.sub(r"\s+", " ", text).strip()


def clean_text(text: str) -> str:
    """Clean picture-text HTML comments and <br> tags into plain text."""
    text = re.sub(r"<!--\s*(Start|End) of picture text\s*-->", "", text)
    text = text.replace("<br>", "\n")
    text = re.sub(r"</?u>", "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def is_references_heading(heading: str) -> bool:
    return bool(re.match(r"^(references|bibliography)\b", heading.strip(), re.IGNORECASE))


def is_appendix_heading(heading: str) -> bool:
    return bool(re.match(r"^(online\s+)?appendix\b", heading.strip(), re.IGNORECASE))


def extract_sections(parsed_doc: dict) -> list[dict]:
    """Walk page-by-page, skip References, and group text by (section, page_num)."""
    blocks = []
    current_section = "Title / Header"
    in_references = False

    for page in parsed_doc["pages"]:
        page_num = page["page_num"]
        lines = clean_text(page["text"]).splitlines()
        buffer = []

        def flush():
            nonlocal buffer
            content = "\n".join(buffer).strip()
            if content and not in_references:
                blocks.append({
                    "section": current_section,
                    "page_num": page_num,
                    "text": content,
                })
            buffer = []

        for line in lines:
            stripped = line.strip()

            # Check Markdown headings (#, ##, ###, ####)
            m_head = HEADING_RE.match(stripped)
            if m_head:
                heading = clean_heading(m_head.group(2))

                if is_references_heading(heading):
                    flush()
                    in_references = True
                    continue

                if in_references:
                    # Only exit References if an Appendix starts (e.g., pair_01_A)
                    if is_appendix_heading(heading):
                        in_references = False
                    else:
                        continue

                # Ignore very long headings (usually misparsed paragraphs or running headers)
                if 2 <= len(heading) <= 120:
                    flush()
                    current_section = heading
                    buffer.append(heading)
                    continue

            # Handle "**Abstract** ..." when not formatted as a '#' heading (e.g., pair_01_B)
            m_abs = ABSTRACT_RE.match(stripped)
            if m_abs and not in_references:
                flush()
                current_section = "Abstract"
                buffer.append("Abstract: " + m_abs.group(1))
                continue

            if not in_references:
                buffer.append(line)

        flush()

    return blocks


def chunk_document(parsed_doc: dict, splitter: RecursiveCharacterTextSplitter) -> list[dict]:
    """Split a parsed paper's section blocks into overlapping chunks with metadata."""
    blocks = extract_sections(parsed_doc)
    chunks = []
    short_paper = "A" if parsed_doc["paper_label"] == "Paper A" else "B"

    idx = 0
    for block in blocks:
        splits = splitter.split_text(block["text"])
        for text in splits:
            text = text.strip()
            if len(text) < 40:  # skip tiny stray fragments (e.g., lone page numbers)
                continue
            idx += 1
            chunks.append({
                "chunk_id": f"{parsed_doc['pair_id']}_{short_paper}_{idx:04d}",
                "pair_id": parsed_doc["pair_id"],
                "paper_label": parsed_doc["paper_label"],
                "source_file": parsed_doc["source_file"],
                "title": parsed_doc["title"],
                "section": block["section"],
                "page_num": block["page_num"],
                "text": text,
            })

    return chunks


def main():
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    all_chunks = []
    print(f"{'Paper':<14} {'Sections':>9} {'Chunks':>8} {'Avg Chars':>10}")
    print("-" * 46)

    for json_path in sorted(PARSED_DIR.glob("pair_*.json")):
        parsed_doc = json.loads(json_path.read_text(encoding="utf-8"))
        chunks = chunk_document(parsed_doc, splitter)
        all_chunks.extend(chunks)

        unique_sections = len({c["section"] for c in chunks})
        avg_len = int(sum(len(c["text"]) for c in chunks) / max(len(chunks), 1))
        print(f"{json_path.stem:<14} {unique_sections:>9} {len(chunks):>8} {avg_len:>10}")

    with OUT_FILE.open("w", encoding="utf-8") as f:
        for chunk in all_chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print("-" * 46)
    print(f"Saved {len(all_chunks)} total chunks to {OUT_FILE}")

    # Spot-check: print 1 sample chunk from pair_02_A
    sample = next((c for c in all_chunks if c["pair_id"] == "pair_02" and "Weight" in c["section"]), all_chunks[0])
    print("\n--- Sample Chunk ---")
    print(f"ID:      {sample['chunk_id']}")
    print(f"Paper:   {sample['paper_label']} ({sample['source_file']}, p. {sample['page_num']})")
    print(f"Section: {sample['section']}")
    print(f"Text:    {sample['text'][:350]}...")


if __name__ == "__main__":
    main()