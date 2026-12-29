import json
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

CHUNKS_FILE = Path("data/chunks_baseline.jsonl")
CHROMA_DIR = Path("data/chroma_db")
COLLECTION_NAME = "papers_baseline"
EMBED_MODEL_NAME = "BAAI/bge-small-en-v1.5"
BGE_QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


def load_chunks(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def build_index(chunks: list[dict], model: SentenceTransformer) -> chromadb.Collection:
    """Embed all chunks and store them in a persistent ChromaDB collection."""
    CHROMA_DIR.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    # Recreate collection cleanly so re-running the script won't cause duplicate IDs
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass

    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    texts = [c["text"] for c in chunks]
    print(f"Embedding {len(texts)} chunks with {EMBED_MODEL_NAME}...")
    embeddings = model.encode(
        texts,
        batch_size=64,
        normalize_embeddings=True,
        show_progress_bar=True,
    ).tolist()

    # Insert into ChromaDB in batches
    batch_size = 256
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        batch_embs = embeddings[i : i + batch_size]

        collection.add(
            ids=[c["chunk_id"] for c in batch],
            documents=[c["text"] for c in batch],
            embeddings=batch_embs,
            metadatas=[
                {
                    "pair_id": c["pair_id"],
                    "paper_label": c["paper_label"],
                    "source_file": c["source_file"],
                    "title": c["title"],
                    "section": c["section"],
                    "page_num": c["page_num"],
                }
                for c in batch
            ],
        )

    print(f"Indexed {collection.count()} chunks into '{COLLECTION_NAME}' at {CHROMA_DIR}")
    return collection


def sanity_check(collection: chromadb.Collection, model: SentenceTransformer):
    """Run one quick test query per pair to verify Paper A and Paper B retrieval."""
    test_queries = {
        "pair_01": "effect of unconditional guaranteed cash income on employment and hours worked",
        "pair_02": "8-hour time-restricted eating effect on weight loss compared to control group",
        "pair_03": "light to moderate alcohol consumption and risk of cardiovascular disease",
    }

    print("\n=== Retrieval Sanity Check (Top 2 per paper) ===")
    for pair_id, query in test_queries.items():
        q_emb = model.encode(
            BGE_QUERY_PREFIX + query,
            normalize_embeddings=True,
        ).tolist()

        print(f"\n[{pair_id}] Query: {query}")
        for paper_label in ("Paper A", "Paper B"):
            res = collection.query(
                query_embeddings=[q_emb],
                n_results=2,
                where={"$and": [{"pair_id": pair_id}, {"paper_label": paper_label}]},
            )
            for doc, meta, dist in zip(
                res["documents"][0], res["metadatas"][0], res["distances"][0]
            ):
                sim = 1.0 - dist  # cosine similarity
                snippet = doc.replace("\n", " ")[:110]
                print(
                    f"  {paper_label} | sim={sim:.3f} | p.{meta['page_num']:<3} "
                    f"| {meta['section'][:35]:<35} | {snippet}..."
                )


def main():
    chunks = load_chunks(CHUNKS_FILE)
    model = SentenceTransformer(EMBED_MODEL_NAME)
    collection = build_index(chunks, model)
    sanity_check(collection, model)


if __name__ == "__main__":
    main()