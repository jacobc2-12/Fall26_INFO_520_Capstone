import os
from fastmcp import FastMCP
from google.cloud import firestore

mcp = FastMCP("tickets")
db = firestore.Client()

@mcp.tool()
def create_ticket(student_id: str, summary: str) -> dict:
    """Open an IT ticket. Returns the new ticket ID."""
    ref = db.collection("tickets").document()
    ref.set({"student_id": student_id, "summary": summary, "status": "open"})
    return {"ticket_id": ref.id, "status": "open"}

@mcp.tool()
def get_ticket_status(ticket_id: str) -> dict:
    """Look up a ticket by ID."""
    doc = db.collection("tickets").document(ticket_id).get()
    return doc.to_dict() if doc.exists else {"error": "not found"}

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0",
            port=int(os.getenv("PORT", 8080)))