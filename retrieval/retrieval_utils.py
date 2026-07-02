import json

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


COLLECTION_NAME = "section_topic_chunks"

SECTIONS_JSON = "extracted_texts/CoEEC_sections.json"


# Load model once
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Connect once
client = QdrantClient(
    path="./qdrant_data"
)

# Load sections once
with open(SECTIONS_JSON, "r", encoding="utf-8") as f:
    sections = json.load(f)


def retrieve_section_context(
    query: str,
    retrieval_top_k: int = 10,
    max_sections: int = 3
):
    """
    Retrieve topic chunks from Qdrant, group them by section,
    keep the highest-scoring topic for each section,
    and return only the top unique sections.
    """

    query_vector = model.encode(query).tolist()

    hits = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=retrieval_top_k
    ).points

    unique_sections = {}

    for hit in hits:

        payload = hit.payload
        section_id = payload["section_id"]

        # Keep only the highest-scoring hit for each section
        if (
            section_id not in unique_sections
            or hit.score > unique_sections[section_id]["score"]
        ):

            section_data = sections.get(section_id, {})

            unique_sections[section_id] = {
                "score": hit.score,
                "section_id": section_id,
                "section": payload["section"],
                "subsection": payload["subsection"],
                "topic": payload["topic"],
                "page": payload["page"],
                "matched_topic_text": payload["text"],
                "section_text": section_data.get(
                    "text",
                    "Section text not found."
                ),
            }

    # Convert dictionary to list
    results = list(unique_sections.values())

    # Sort by similarity score
    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    # Return only the best sections
    return results[:max_sections]


def close():
    client.close()