from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

model = SentenceTransformer("all-MiniLM-L6-v2")
client = QdrantClient(path="./qdrant_data")

print("Embedding model loaded")
print(client.get_collections())

client.close()