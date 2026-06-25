from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

model = SentenceTransformer(
    "all-MiniLM-L6-v2",
    local_files_only=True
)

client = QdrantClient(path="./qdrant_data")

query = "Wwho is owner of enterprize"

query_vector = model.encode(query).tolist()

results = client.query_points(
    collection_name="documents",
    query=query_vector,
    limit=3
)

for point in results.points:
    print("\nScore:", point.score)
    print("Page:", point.payload["page"])
    #print(point.payload["text"][:300])

client.close()