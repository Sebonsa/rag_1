import json
from qdrant_client import QdrantClient

COLLECTION_NAME = "section_topic_chunks"

OUTPUT_FILE = (
    "exported_collections/"
    "section_topic_chunks_export.json"
)

client = QdrantClient(
    path="./qdrant_data"
)

all_points = []
offset = None

while True:
    points, offset = client.scroll(
        collection_name=COLLECTION_NAME,
        limit=100,
        offset=offset,
        with_payload=True,
        with_vectors=True
    )

    if not points:
        break

    for point in points:
        all_points.append({
            "id": point.id,
            "vector": ", ".join(map(str, point.vector)),
            "payload": point.payload
        })

    if offset is None:
        break

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as f:
    json.dump(
        all_points,
        f,
        indent=2,
        ensure_ascii=False
    )

client.close()

print(
    f"Exported {len(all_points)} points "
    f"to {OUTPUT_FILE}"
)