import json
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

COLLECTION_NAME = "section_topic_chunks"

SECTIONS_JSON = (
    "extracted_texts/CoEEC_sections.json"
)

# -------------------------
# Load embedding model
# -------------------------
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# -------------------------
# Connect Qdrant
# -------------------------
client = QdrantClient(
    path="./qdrant_data"
)

# -------------------------
# Load sections
# -------------------------
with open(
    SECTIONS_JSON,
    "r",
    encoding="utf-8"
) as f:
    sections = json.load(f)


# -------------------------
# Query Loop
# -------------------------
while True:

    query = input("\nQuery (or 'exit'): ").strip()

    if query.lower() == "exit":
        break

    query_vector = model.encode(
        query
    ).tolist()

    results = client.query_points(
    collection_name=COLLECTION_NAME,
    query=query_vector,
    limit=3
    ).points

    print("\n" + "=" * 80)

    for rank, hit in enumerate(results, start=1):

        payload = hit.payload

        section_id = payload["section_id"]

        section_data = sections.get(
            section_id,
            {}
        )

        section_text = section_data.get(
            "text",
            "Section text not found."
        )

        print(f"\nResult {rank}")
        print("-" * 80)

        print(
            f"Score: {hit.score:.4f}"
        )

        print(
            f"Section: {payload['section']}"
        )

        print(
            f"Subsection: {payload['subsection']}"
        )

        print(
            f"Topic: {payload['topic']}"
        )

        print(
            f"Page: {payload['page']}"
        )

        print(
            f"Section ID: {section_id}"
        )

        print("\nMatched Topic Text:")
        print(payload["text"])

        print("\nFull Section Text:")
        print(section_text[:2000])

    print("\n" + "=" * 80)

    client.close()