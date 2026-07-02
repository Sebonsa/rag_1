from retrieval_utils import (
    retrieve_section_context,
    close,
)


while True:

    query = input("\nQuery (or 'exit'): ").strip()

    if query.lower() == "exit":
        break

    results = retrieve_section_context(
        query,
        retrieval_top_k=10,
        max_sections=3,
    )

    if not results:
        print("\nNo relevant sections found.")
        continue

    print("\n" + "=" * 80)

    for rank, result in enumerate(results, start=1):

        print(f"\nResult {rank}")
        print("-" * 80)

        print(f"Score      : {result['score']:.4f}")
        print(f"Section    : {result['section']}")
        print(f"Subsection : {result['subsection']}")
        print(f"Topic      : {result['topic']}")
        print(f"Page       : {result['page']}")
        print(f"Section ID : {result['section_id']}")

        print("\nMatched Topic")
        print(result["matched_topic_text"])

        print("\nFull Section")
        print(result["section_text"])

    print("\n" + "=" * 80)

close()