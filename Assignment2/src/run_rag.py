import argparse
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from openai import OpenAI
from sentence_transformers import SentenceTransformer

CHROMA_DIR = Path("data/chroma_db")
OUTPUTS_DIR = Path("outputs")
EMBED_MODEL_NAME = "BAAI/bge-small-en-v1.5"
BGE_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

PAIRS = [
    ("pair_01", "pair_01_gl.json"),
    ("pair_02", "pair_02_gl.json"),
    ("pair_03", "pair_03_gl.json"),
]

# Your best Assignment 1 prompt (prompt_2), updated with Part 2 citation rules
PROMPT_TEMPLATE = """You are an expert research assistant specializing in scientific literature analysis and the identification of disagreements between empirical research studies.

Your task is to identify and explain the precise scientific conflict between two research papers that investigate the same or closely related research questions but report different conclusions.

Instead of immediately deciding whether the papers disagree, systematically compare their research questions, methodologies, and findings before making a final assessment.

Conflict Taxonomy:

Use exactly one of the following six conflict categories:

- contradictory_results: The studies report opposing findings for the same research question.
- methodological_disagreement: Differences in methods, data, or experimental setups lead to different conclusions.
- replication_failure: A later study cannot reproduce a result reported by an earlier study.
- definition_scope_mismatch: The apparent conflict may result from different definitions, populations, or experimental conditions.
- effect_size_disagreement: Both studies find an effect in the same direction but estimate very different magnitudes.
- outdated_information: A claim from an earlier paper is challenged by more recent evidence.

Follow this structured comparison procedure:

Step 1: Research Question and Core Claim Extraction
- Identify the central research question investigated by Paper A and Paper B.
- Extract the main empirical claim and conclusion of each paper.
- Determine whether both papers address the same or closely related scientific question.

Step 2: Methodological and Scope Comparison
Compare the following aspects where information is available:
- Research methodologies and experimental designs.
- Datasets, sample populations, and sample sizes.
- Experimental setups, baselines, and evaluation procedures.
- Definitions of key concepts, variables, interventions, and outcomes.
- Relevant assumptions and limitations.

Step 3: Findings Comparison
- Compare the main findings and conclusions of both papers.
- Determine whether their results agree or disagree in direction.
- Examine whether they report substantially different effect magnitudes.
- Identify whether one paper successfully reproduces or fails to reproduce the findings of the other.
- Consider whether newer evidence challenges an earlier conclusion.

Step 4: Conflict Diagnosis
- Determine the precise scientific claim on which the papers disagree.
- Decide whether the disagreement represents a genuine contradiction or is better explained by differences in methodology, definitions, populations, or experimental conditions.
- Classify the disagreement using the six conflict categories provided above.

Step 5: Final Assessment
Provide a concise explanation of the identified conflict, referring to the relevant differences in findings, methodologies, or research scope.

Important instructions:
- Use ONLY the retrieved passages provided below. Do not introduce external information or unsupported assumptions.
- Do not invent experimental results, statistics, or methodological details.
- Every factual statement in the explanation MUST include an inline citation to the exact passage it relies on, using the header format: [Paper A, <Section>, p. <Page>] or [Paper B, <Section>, p. <Page>].
- Only cite sections and pages that actually appear in the provided passages below.
- If the provided passages do not contain sufficient evidence to establish the conflict or its underlying cause, explicitly acknowledge this limitation in the explanation.
- Keep the explanation between 2 and 4 sentences.
- Perform the structured comparison internally, but return ONLY the final JSON object.

Paper A (Title: {title_a}):
{passages_a}

Paper B (Title: {title_b}):
{passages_b}

Return your answer strictly as a valid JSON object using the following schema:

{{
  "conflicting_claim": "A concise statement of the specific scientific claim on which the two papers disagree.",
  "conflict_type": "One of the six conflict categories using its exact snake_case identifier.",
  "explanation": "2 to 4 sentences explaining the disagreement, with inline citations like [Paper A, Section, p. X] for every statement."
}}

Return only the valid JSON object. Do not include reasoning traces, additional commentary, headings, or Markdown formatting.
"""


def retrieve_passages(
    collection: chromadb.Collection,
    embed_model: SentenceTransformer,
    pair_id: str,
    paper_label: str,
    query: str,
    top_k: int,
) -> list[dict]:
    """Retrieve top_k chunks for a single paper within a pair."""
    q_emb = embed_model.encode(
        BGE_QUERY_PREFIX + query,
        normalize_embeddings=True,
    ).tolist()

    res = collection.query(
        query_embeddings=[q_emb],
        n_results=top_k,
        where={"$and": [{"pair_id": pair_id}, {"paper_label": paper_label}]},
    )

    passages = []
    for chunk_id, doc, meta, dist in zip(
        res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0]
    ):
        passages.append({
            "chunk_id": chunk_id,
            "paper_label": paper_label,
            "section": meta["section"],
            "page_num": meta["page_num"],
            "similarity": round(1.0 - dist, 4),
            "text": doc,
        })
    return passages


def format_passages(passages: list[dict]) -> str:
    """Format retrieved chunks with clear Paper / Section / Page headers for citation."""
    blocks = []
    for i, p in enumerate(passages, start=1):
        header = f"[{p['paper_label']}, {p['section']}, p. {p['page_num']}] (Passage {i})"
        blocks.append(f"{header}\n{p['text']}")
    return "\n\n---\n\n".join(blocks)


def parse_json_response(raw_text: str) -> dict:
    """Strip optional ```json fences and parse the model's JSON object."""
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        raise ValueError(f"Could not find JSON object in model output:\n{raw_text}")
    return json.loads(match.group(0))


def write_review_markdown(results: list[dict], out_path: Path, run_name: str, top_k: int):
    """Create a human-readable Markdown report for checking citations & evidence."""
    lines = [
        f"# RAG Evaluation Review — `{run_name}` (top_k={top_k} per paper)\n",
        "## Summary Table\n",
        "| Pair | Gold Conflict Type | Assgn 1 (`prompt_2`) | Assgn 2 (RAG) | Match? |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        match = "YES" if r["rag_prediction"]["conflict_type"] == r["gold"]["conflict_type"] else "NO"
        lines.append(
            f"| `{r['pair_id']}` | `{r['gold']['conflict_type']}` | "
            f"`{r['assignment1_prompt2']['conflict_type']}` | "
            f"`{r['rag_prediction']['conflict_type']}` | {match} |"
        )

    for r in results:
        lines.append(f"\n---\n\n## {r['pair_id']}\n")
        lines.append(f"- **Query:** {r['query']}")
        lines.append(f"- **Gold Type:** `{r['gold']['conflict_type']}`")
        lines.append(f"- **Assgn 1 (`prompt_2`) Type:** `{r['assignment1_prompt2']['conflict_type']}`")
        lines.append(f"- **Assgn 2 (RAG) Type:** `{r['rag_prediction']['conflict_type']}`")
        lines.append(f"- **RAG Claim:** {r['rag_prediction']['conflicting_claim']}")
        lines.append(f"\n### RAG Explanation (with citations)\n\n{r['rag_prediction']['explanation']}\n")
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
    parser = argparse.ArgumentParser(description="Run RAG conflict detection.")
    parser.add_argument("--collection", default="papers_baseline", help="ChromaDB collection name")
    parser.add_argument("--top-k", type=int, default=5, help="Passages retrieved per paper")
    parser.add_argument("--run-name", default="baseline", help="Name for output files")
    args = parser.parse_args()

    load_dotenv()
    client = OpenAI(
        api_key=os.environ["ACADEMIC_CLOUD_API_KEY"],
        base_url=os.environ["BASE_URL"],
    )
    model_name = os.environ["MODEL"]

    embed_model = SentenceTransformer(EMBED_MODEL_NAME)
    chroma_client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = chroma_client.get_collection(args.collection)

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    results = []

    for pair_id, gl_file in PAIRS:
        pair_dir = Path(pair_id)
        gold = json.loads((pair_dir / gl_file).read_text(encoding="utf-8"))
        a1_preds = json.loads((pair_dir / "predictions.json").read_text(encoding="utf-8"))

        # Baseline query: the pair's conflicting claim
        query = gold["conflicting_claim"]

        retrieved_a = retrieve_passages(collection, embed_model, pair_id, "Paper A", query, args.top_k)
        retrieved_b = retrieve_passages(collection, embed_model, pair_id, "Paper B", query, args.top_k)

        prompt = PROMPT_TEMPLATE.format(
            title_a=gold["paper_a"]["title"],
            title_b=gold["paper_b"]["title"],
            passages_a=format_passages(retrieved_a),
            passages_b=format_passages(retrieved_b),
        )

        print(f"Running LLM for {pair_id} ({model_name}, top_k={args.top_k})...")
        response = client.chat.completions.create(
            model=model_name,
            temperature=0.0,
            messages=[{"role": "user", "content": prompt}],
        )
        raw_output = response.choices[0].message.content or ""
        prediction = parse_json_response(raw_output)

        print(f"  Gold: {gold['conflict_type']} | RAG: {prediction['conflict_type']}")
        print(f"  Explanation: {prediction['explanation']}\n")

        results.append({
            "pair_id": pair_id,
            "run_name": args.run_name,
            "collection": args.collection,
            "top_k_per_paper": args.top_k,
            "model": model_name,
            "evaluated_at": datetime.now(timezone.utc).isoformat(),
            "query": query,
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

    json_out = OUTPUTS_DIR / f"rag_{args.run_name}.json"
    json_out.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    md_out = OUTPUTS_DIR / f"rag_{args.run_name}_review.md"
    write_review_markdown(results, md_out, args.run_name, args.top_k)

    print(f"Saved JSON to:   {json_out}")
    print(f"Saved Review to: {md_out}")


if __name__ == "__main__":
    main()