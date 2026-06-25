import json
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct

COLLECTION_NAME = "topic_chunks"

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

client = QdrantClient(
    path="./qdrant_data"
)

embedding_size = model.get_embedding_dimension()
try:
    client.delete_collection(COLLECTION_NAME)
except:
    pass

client.create_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(
        size=embedding_size,
        distance=Distance.COSINE
    )
)

with open("topic_chunks.json", "r", encoding="utf-8") as f:
    chunks = json.load(f)

points = []

for idx, chunk in enumerate(chunks):

    text_to_embed = (
        f"Topic: {chunk['topic']}\n\n"
        f"{chunk['text']}"
    )

    vector = model.encode(text_to_embed).tolist()

    points.append(
        PointStruct(
            id=idx,
            vector=vector,
            payload={
                "document": chunk["document"],
                "page": chunk["page"],
                "topic": chunk["topic"],
                "text": chunk["text"]
            }
        )
    )

client.upsert(
    collection_name=COLLECTION_NAME,
    points=points
)

client.close()
print(f"Stored {len(points)} chunks in Qdrant")