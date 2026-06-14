from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct

# Load embedding model
model = SentenceTransformer(
    "all-MiniLM-L6-v2",
    local_files_only=True
)

# Connect to local Qdrant
client = QdrantClient(path="./qdrant_data")

# Read PDF
reader = PdfReader("data/ASTU_Ent_1.pdf")

points = []

for page_num, page in enumerate(reader.pages):

    text = page.extract_text()

    if not text:
        continue

    # Generate embedding
    vector = model.encode(text).tolist()

    point = PointStruct(
        id=page_num + 1,
        vector=vector,
        payload={
            "page": page_num + 1,
            "text": text,
            "source": "ASTU_Ent_1.pdf"
        }
    )

    points.append(point)

# Store in Qdrant
client.upsert(
    collection_name="documents",
    points=points
)

print(f"Stored {len(points)} chunks!")

client.close()