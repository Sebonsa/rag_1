from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance

client = QdrantClient(path="./qdrant_data")

client.create_collection(
    collection_name="topic_chunks",
    vectors_config=VectorParams(
        size=384,
        distance=Distance.COSINE
    )
)

print("topic_chunks collection created")

client.close()