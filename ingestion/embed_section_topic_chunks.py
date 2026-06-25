import json
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)

COLLECTION_NAME = "section_topic_chunks"

INPUT_JSON = (
    "extracted_texts/CoEEC_section_topic_chunks.json"
)

# --------------------------------
# Load embedding model
# --------------------------------
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# --------------------------------
# Connect to local Qdrant
# --------------------------------
client = QdrantClient(
    path="./qdrant_data"
)

# --------------------------------
# Load chunks
# --------------------------------
with open(INPUT_JSON, "r", encoding="utf-8") as f:
    chunks = json.load(f)

print(f"Loaded {len(chunks)} chunks")

# --------------------------------
# Create collection
# --------------------------------
embedding_size = model.get_sentence_embedding_dimension()

existing = [
    c.name
    for c in client.get_collections().collections
]

if COLLECTION_NAME not in existing:
    client.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(
            size=embedding_size,
            distance=Distance.COSINE
        )
    )

    print(f"Created collection: {COLLECTION_NAME}")
else:
    print(f"Collection already exists: {COLLECTION_NAME}")

# --------------------------------
# Build points
# --------------------------------
points = []

for idx, chunk in enumerate(chunks):

    embedding_text = f"""
Section: {chunk['section']}

Subsection: {chunk['subsection']}

Topic: {chunk['topic']}

{chunk['text']}
""".strip()

    vector = model.encode(
        embedding_text
    ).tolist()

    payload = {
        "chunk_id": chunk["chunk_id"],
        "document": chunk["document"],
        "page": chunk["page"],
        "section_id": chunk["section_id"],
        "section": chunk["section"],
        "subsection": chunk["subsection"],
        "topic": chunk["topic"],
        "text": chunk["text"]
    }

    points.append(
        PointStruct(
            id=idx + 1,
            vector=vector,
            payload=payload
        )
    )

# --------------------------------
# Upload
# --------------------------------
client.upsert(
    collection_name=COLLECTION_NAME,
    points=points
)



client.close()
print(
    f"Stored {len(points)} vectors "
    f"in collection '{COLLECTION_NAME}'"
)