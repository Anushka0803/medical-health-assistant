
from pathlib import Path
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

CHUNKS_FILE = BASE_DIR / "rag" / "processed" / "chunks.json"
OUTPUT_FOLDER = BASE_DIR / "rag" / "processed"

# Load chunks
with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    chunks = json.load(file)

texts = [chunk["text"] for chunk in chunks]

# Load embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

# Convert text into embeddings
print("Creating embeddings...")

embeddings = model.encode(
    texts,
    convert_to_numpy=True,
    normalize_embeddings=True
)

# Save embeddings
embeddings = embeddings.astype("float32")

np.save(OUTPUT_FOLDER / "embeddings.npy", embeddings)

# Create FAISS index
dimension = embeddings.shape[1]

index = faiss.IndexFlatIP(dimension)
index.add(embeddings)

# Save FAISS index
faiss.write_index(
    index,
    str(OUTPUT_FOLDER / "faiss.index")
)

print("Embeddings created successfully!")
print("Total chunks:", len(chunks))
print("Embedding dimensions:", dimension)
print("FAISS index created successfully!")
