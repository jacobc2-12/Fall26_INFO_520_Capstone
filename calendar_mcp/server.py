import os
from fastmcp import FastMCP

mcp = FastMCP("calendar")
SLOTS = {"2026-W48": ["Tue 10:00", "Thu 14:00"]}  # fake data only
BOOKED = {}

@mcp.tool()
def list_slots(week: str) -> list[str]:
    """Open advising slots for an ISO week such as 2026-W48."""
    return [s for s in SLOTS.get(week, []) if s not in BOOKED]

@mcp.tool()
def book_slot(student_id: str, slot: str) -> str:
    """Book one slot for a fake student ID."""
    BOOKED[slot] = student_id
    return f"Booked {slot} for {student_id}"

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0",
            port=int(os.getenv("PORT", 8080)))