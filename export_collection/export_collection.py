from qdrant_client import QdrantClient
import json

client = QdrantClient(path="./qdrant_data")

points, _ = client.scroll(
    collection_name="topic_chunks",
    limit=100,
    with_payload=True,
    with_vectors=True
)

data = []

for point in points:
    data.append({
    "id": point.id,
    "vector": ", ".join(map(str, point.vector)),
    "payload": point.payload
})

with open("export_topic_chanks.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4)

client.close()

print("Exported!")