from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

COLLECTION_NAME = "topic_chunks"

client = QdrantClient(path="./qdrant_data")

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

query = input("Enter your question: ")

query_vector = model.encode(query).tolist()

results = client.query_points(
    collection_name=COLLECTION_NAME,
    query=query_vector,
    limit=3
).points

print("\n" + "=" * 60)
print(f"Collection: {COLLECTION_NAME}")
print("=" * 60)

for i, result in enumerate(results, start=1):

    payload = result.payload

    print(f"\nResult #{i}")
    print(f"Score    : {result.score:.4f}")
    print(f"Document : {payload['document']}")
    print(f"Page     : {payload['page']}")
    print(f"Topic    : {payload['topic']}")

    # print("\nText:")
    # print(payload["text"][:500])

    print("-" * 60)

client.close()