import os
from google.cloud import storage
from fastmcp import FastMCP

mcp = FastMCP("kb")

BUCKET_NAME = "campus_files"
LIBRARY_PREFIX = "Library/"
IT_PREFIX = "IT/"   # change if your IT folder has a different name


def search_folder(prefix: str, question: str, label: str) -> str:
    """Search .txt files under one bucket folder and return the best excerpts."""
    bucket = storage.Client().bucket(BUCKET_NAME)
    keywords = [w.lower().strip("?.,!") for w in question.split() if len(w) > 3]
    matches = []

    for blob in bucket.list_blobs(prefix=prefix):
        if not blob.name.lower().endswith(".txt"):
            continue
        try:
            text = blob.download_as_text()
            lower = text.lower()
            score, best = 0, -1
            for k in keywords:
                pos = lower.find(k)
                if pos != -1:
                    score += 1
                    if best == -1:
                        best = pos
            if score > 0:
                start, end = max(0, best - 250), min(len(text), best + 750)
                matches.append({"score": score, "document": blob.name,
                                "snippet": text[start:end].strip()})
        except Exception as e:
            print(f"Error reading {blob.name}: {e}")

    if not matches:
        return f"No matching information was found in the {label} knowledge base."

    matches.sort(key=lambda m: m["score"], reverse=True)
    return "\n\n".join(
        f"Source Document: {m['document']}\n\n{m['snippet']}\n{'-' * 60}"
        for m in matches[:3])


@mcp.tool()
def search_library_documents(question: str) -> str:
    """Search library documents (hours, study rooms, events, services) and return the best excerpts."""
    return search_folder(LIBRARY_PREFIX, question, "library")


@mcp.tool()
def search_it_documents(question: str) -> str:
    """Search IT help documents (Wi-Fi, passwords, software, devices) and return the best excerpts."""
    return search_folder(IT_PREFIX, question, "IT")


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0",
            port=int(os.getenv("PORT", 8080)))
