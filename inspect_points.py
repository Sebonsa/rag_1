from qdrant_client import QdrantClient

client = QdrantClient(path="./qdrant_data")

points, _ = client.scroll(
    collection_name="documents",
    limit=10,
    with_payload=True,
    with_vectors=False
)

for point in points:
    print("\nID:", point.id)
    print("Payload:", point.payload)

client.close()