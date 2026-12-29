import json
import os
from datetime import datetime, timezone
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from openai import OpenAI
from sentence_transformers import SentenceTransformer

# Reuse helpers and exact same prompt/settings from our baseline script
from run_rag import (
    CHROMA_DIR,
    EMBED_MODEL_NAME,
    OUTPUTS_DIR,
    PAIRS,
    PROMPT_TEMPLATE,
    format_passages,
    parse_json_response,
    retrieve_passages,
)

PARSED_DIR = Path("data/parsed")
COLLECTION_NAME = "papers_baseline"
TOP_K = 5
RUN_NAME = "separate_queries"

QUERY_GEN_PROMPT = """You are helping a scientific RAG retrieval system find the exact evidence needed to compare two papers on a disputed claim.

Disputed claim:
{claim}

Paper A (Title & Page 1 excerpt):
Title: {title_a}
{excerpt_a}

Paper B (Title & Page 1 excerpt):
Title: {title_b}
{excerpt_b}

Task:
Write TWO separate, focused search queries — one for Paper A and one for Paper B.
- Each query should use that specific paper's own terminology (e.g., how it names its outcomes, intervention, population, or statistical methods).
- Aim each query specifically at retrieving that paper's **methods/outcome definitions, empirical results, and results tables** related to the disputed claim (not just high-level background).
- Keep each query concise (15 to 30 words).

Return ONLY a valid JSON object:
{{
  "query_a": "Focused retrieval query for Paper A",
  "query_b": "Focused retrieval query for Paper B"
}}
"""


def get_page1_excerpt(pair_id: str, short_paper: str, max_chars: int = 1800) -> str:
    """Read page 1 text from the parsed JSON (Title + Abstract) for query generation."""
    parsed = json.loads((PARSED_DIR / f"{pair_id}_{short_paper}.json").read_text(encoding="utf-8"))
    page1 = parsed["pages"][0]["text"]
    return page1[:max_chars]


def generate_separate_queries(
    client: OpenAI,
    model_name: str,
    claim: str,
    title_a: str,
    excerpt_a: str,
    title_b: str,
    excerpt_b: str,
) -> tuple[str, str]:
    """Ask the LLM to produce a tailored retrieval query for Paper A and Paper B."""
    prompt = QUERY_GEN_PROMPT.format(
        claim=claim,
        title_a=title_a,
        excerpt_a=excerpt_a,
        title_b=title_b,
        excerpt_b=excerpt_b,
    )
    response = client.chat.completions.create(
        model=model_name,
        temperature=0.0,
        messages=[{"role": "user", "content": prompt}],
    )
    parsed = parse_json_response(response.choices[0].message.content or "")
    return parsed["query_a"], parsed["query_b"]


def write_comparison_markdown(results: list[dict], baseline_map: dict, out_path: Path):
    """Write a side-by-side review comparing Gold, Assgn 1, Baseline RAG, and Improved RAG."""
    lines = [
        f"# RAG Part 3 Evaluation — `{RUN_NAME}` (top_k={TOP_K} per paper)\n",
        "## Summary Comparison Table\n",
        "| Pair | Gold Type | Assgn 1 (`prompt_2`) | Assgn 2 Baseline | Assgn 2 Separate Queries | Improved Match? |",
        "|---|---|---|---|---|---|",
    ]
    for r in results:
        pid = r["pair_id"]
        base_type = baseline_map[pid]["rag_prediction"]["conflict_type"] if pid in baseline_map else "N/A"
        imp_type = r["rag_prediction"]["conflict_type"]
        match = "YES" if imp_type == r["gold"]["conflict_type"] else "NO"
        lines.append(
            f"| `{pid}` | `{r['gold']['conflict_type']}` | "
            f"`{r['assignment1_prompt2']['conflict_type']}` | "
            f"`{base_type}` | `{imp_type}` | {match} |"
        )

    for r in results:
        pid = r["pair_id"]
        lines.append(f"\n---\n\n## {pid}\n")
        lines.append(f"- **Query A:** {r['query_a']}")
        lines.append(f"- **Query B:** {r['query_b']}")
        lines.append(f"- **Gold Type:** `{r['gold']['conflict_type']}`")
        lines.append(f"- **Improved RAG Type:** `{r['rag_prediction']['conflict_type']}`")
        lines.append(f"- **RAG Claim:** {r['rag_prediction']['conflicting_claim']}")
        lines.append(f"\n### Improved RAG Explanation (with citations)\n\n{r['rag_prediction']['explanation']}\n")
        lines.append("### Gold Evidence Checklist\n")
        lines.append(f"- **Gold `evidence_a`:** {r['gold']['evidence_a']}")
        lines.append(f"- **Gold `evidence_b`:** {r['gold']['evidence_b']}\n")

        for label, key in [("Paper A", "retrieved_a"), ("Paper B", "retrieved_b")]:
            lines.append(f"### Retrieved Passages — {label}\n")
            for i, p in enumerate(r[key], start=1):
                lines.append(
                    f"**{i}. [{label}, {p['section']}, p. {p['page_num']}]** "
                    f"(`{p['chunk_id']}`, sim={p['similarity']})\n"
                )
                lines.append(f"> {p['text'].replace(chr(10), ' ')}\n")

    out_path.write_text("\n".join(lines), encoding="utf-8")


def main():
    load_dotenv()
    client = OpenAI(
        api_key=os.environ["ACADEMIC_CLOUD_API_KEY"],
        base_url=os.environ["BASE_URL"],
    )
    model_name = os.environ["MODEL"]

    embed_model = SentenceTransformer(EMBED_MODEL_NAME)
    chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = chroma_client.get_collection(COLLECTION_NAME)

    # Load baseline results for side-by-side comparison table
    baseline_path = OUTPUTS_DIR / "rag_baseline.json"
    baseline_map = {}
    if baseline_path.exists():
        for item in json.loads(baseline_path.read_text(encoding="utf-8")):
            baseline_map[item["pair_id"]] = item

    results = []
    for pair_id, gl_file in PAIRS:
        pair_dir = Path(pair_id)
        gold = json.loads((pair_dir / gl_file).read_text(encoding="utf-8"))
        a1_preds = json.loads((pair_dir / "predictions.json").read_text(encoding="utf-8"))

        # Step 1: Generate separate paper-specific retrieval queries
        query_a, query_b = generate_separate_queries(
            client=client,
            model_name=model_name,
            claim=gold["conflicting_claim"],
            title_a=gold["paper_a"]["title"],
            excerpt_a=get_page1_excerpt(pair_id, "A"),
            title_b=gold["paper_b"]["title"],
            excerpt_b=get_page1_excerpt(pair_id, "B"),
        )
        print(f"\n[{pair_id}] Generated queries:")
        print(f"  Query A: {query_a}")
        print(f"  Query B: {query_b}")

        # Step 2: Retrieve separately from Paper A and Paper B
        retrieved_a = retrieve_passages(collection, embed_model, pair_id, "Paper A", query_a, TOP_K)
        retrieved_b = retrieve_passages(collection, embed_model, pair_id, "Paper B", query_b, TOP_K)

        # Step 3: Run the EXACT same conflict-detection prompt as baseline
        prompt = PROMPT_TEMPLATE.format(
            title_a=gold["paper_a"]["title"],
            title_b=gold["paper_b"]["title"],
            passages_a=format_passages(retrieved_a),
            passages_b=format_passages(retrieved_b),
        )
        response = client.chat.completions.create(
            model=model_name,
            temperature=0.0,
            messages=[{"role": "user", "content": prompt}],
        )
        raw_output = response.choices[0].message.content or ""
        prediction = parse_json_response(raw_output)

        print(f"  Gold: {gold['conflict_type']} | Improved RAG: {prediction['conflict_type']}")
        print(f"  Explanation: {prediction['explanation']}")

        results.append({
            "pair_id": pair_id,
            "run_name": RUN_NAME,
            "collection": COLLECTION_NAME,
            "top_k_per_paper": TOP_K,
            "model": model_name,
            "evaluated_at": datetime.now(timezone.utc).isoformat(),
            "query_a": query_a,
            "query_b": query_b,
            "gold": {
                "conflicting_claim": gold["conflicting_claim"],
                "conflict_type": gold["conflict_type"],
                "evidence_a": gold["evidence_a"],
                "evidence_b": gold["evidence_b"],
            },
            "assignment1_prompt2": a1_preds["prompt_2"],
            "rag_prediction": prediction,
            "raw_response": raw_output,
            "retrieved_a": retrieved_a,
            "retrieved_b": retrieved_b,
        })

    json_out = OUTPUTS_DIR / f"rag_{RUN_NAME}.json"
    json_out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    md_out = OUTPUTS_DIR / f"rag_{RUN_NAME}_review.md"
    write_comparison_markdown(results, baseline_map, md_out)

    print(f"\nSaved JSON to:   {json_out}")
    print(f"Saved Review to: {md_out}")


if __name__ == "__main__":
    main()