import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import os

from dotenv import load_dotenv
from google import genai

from retrieval.retrieval_utils import (
    retrieve_section_context,
    close,
)

# --------------------------------------------------
# Load Gemini API Key
# --------------------------------------------------

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

MODEL = "gemini-2.5-flash"


# --------------------------------------------------
# Build Prompt
# --------------------------------------------------

def build_prompt(question, retrieved_sections):

    context = ""

    for i, section in enumerate(retrieved_sections, start=1):

        context += f"""
====================================================
Section {i}

Section:
{section['section']}

Subsection:
{section['subsection']}

Matched Topic:
{section['topic']}

Content:
{section['section_text']}

====================================================

"""

    prompt = f"""
You are an AI assistant answering questions about university academic program documents.

Rules:

1. Answer ONLY using the provided context.
2. Do NOT invent information.
3. If the answer cannot be found in the context, reply:

"I could not find the answer in the provided document."

4. If multiple sections are relevant, combine their information naturally.
5. Answer clearly and professionally.

Context:

{context}

Question:

{question}

Answer:
"""

    return prompt


# --------------------------------------------------
# Main Loop
# --------------------------------------------------

while True:

    question = input("\nAsk a question (or 'exit'): ").strip()

    if question.lower() == "exit":
        break

    retrieved_sections = retrieve_section_context(
        question,
        retrieval_top_k=10,
        max_sections=3,
    )

    if not retrieved_sections:

        print("\nNo relevant sections found.\n")
        continue

    # --------------------------
    # Retrieval Debug
    # --------------------------

    print("\nRetrieved Sections")
    print("=" * 80)

    for section in retrieved_sections:

        print(
            f"• {section['section']}"
        )

        print(
            f"  Matched Topic : {section['topic']}"
        )

        print(
            f"  Score         : {section['score']:.4f}"
        )

        print()

    # --------------------------
    # Build Prompt
    # --------------------------

    prompt = build_prompt(
        question,
        retrieved_sections
    )

    # --------------------------
    # Gemini
    # --------------------------

    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    print("\n" + "=" * 80)
    print("Gemini Answer")
    print("=" * 80)

    print(response.text)

    print("=" * 80)

close()