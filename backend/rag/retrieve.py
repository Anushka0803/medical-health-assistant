
from pathlib import Path
import json
import faiss
from sentence_transformers import SentenceTransformer

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_FOLDER = BASE_DIR / "rag" / "processed"

CHUNKS_FILE = PROCESSED_FOLDER / "chunks.json"
INDEX_FILE = PROCESSED_FOLDER / "faiss.index"

# Load medical chunks
with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    chunks = json.load(file)

# Load FAISS index
index = faiss.read_index(str(INDEX_FILE))

# Load embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")


def retrieve_information(question, top_k=3):

    # Convert user's question into an embedding
    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    # Search FAISS for similar chunks
    scores, indices = index.search(
        question_embedding.astype("float32"),
        top_k
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        chunk = chunks[idx]

        results.append({
            "topic": chunk.get("topic", "General"),
            "text": chunk["text"],
            "source": chunk["source"],
            "url": chunk["url"],
            "score": float(score)
        })

    return results


# Test the retrieval system
if __name__ == "__main__":

    question = "What are the symptoms of asthma?"

    print("\nUser question:", question)

    results = retrieve_information(question)

    print("\nRelevant medical information:\n")

    for number, result in enumerate(results, start=1):

        print(f"--- Result {number} ---")
        print("Topic:", result["topic"])
        print("Similarity score:", round(result["score"], 3))
        print("Source:", result["source"])
        print("URL:", result["url"])
        print("Text:", result["text"][:500])
        print()
