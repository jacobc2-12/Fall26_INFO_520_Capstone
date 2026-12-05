import os
from google.cloud import storage
from fastmcp import FastMCP

mcp = FastMCP("kb")

BUCKET_NAME = "campus_files"
FOLDER_PREFIX = "Library/"


@mcp.tool()
def search_library_documents(question: str) -> str:
    """
    Search library knowledge-base documents stored in
    Google Cloud Storage and return the best matching excerpts.
    """

    storage_client = storage.Client()
    bucket = storage_client.bucket(BUCKET_NAME)

    keywords = [
        word.lower()
        for word in question.split()
        if len(word) > 3
    ]

    document_matches = []

    for blob in bucket.list_blobs(prefix=FOLDER_PREFIX):

        if not blob.name.lower().endswith(".txt"):
            continue

        try:
            text = blob.download_as_text()
            lower_text = text.lower()

            score = 0
            best_position = -1

            for keyword in keywords:
                position = lower_text.find(keyword)

                if position != -1:
                    score += 1

                    if best_position == -1:
                        best_position = position

            if score > 0:

                start = max(0, best_position - 250)
                end = min(len(text), best_position + 750)

                snippet = text[start:end].strip()

                document_matches.append(
                    {
                        "score": score,
                        "document": blob.name,
                        "snippet": snippet
                    }
                )

        except Exception as e:
            print(f"Error reading {blob.name}: {e}")

    if not document_matches:
        return (
            "No matching information was found in the "
            "library knowledge base."
        )

    document_matches.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    top_matches = document_matches[:3]

    response_parts = []

    for match in top_matches:
        response_parts.append(
            f"Source Document: {match['document']}\n\n"
            f"{match['snippet']}\n"
            f"{'-' * 60}"
        )

    return "\n\n".join(response_parts)


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=int(os.getenv("PORT", 8080))
    )
