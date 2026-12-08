import os
from fastmcp import FastMCP

mcp = FastMCP("kb")
LIBRARY_FAQ = [
    (["hour", "open", "close"], "Library hours: Mon to Thu 8:00 to 22:00, Fri 8:00 to 18:00, Sat and Sun 10:00 to 18:00."),
    (["room", "study", "reserve"], "Study rooms seat 2 to 6 people and can be reserved up to 7 days ahead at the front desk."),
    (["event", "workshop", "club"], "This week: research workshop Tue 15:00, book club Thu 18:00."),
    (["print"], "Printing is 10 cents a page. Print stations are on floor 1."),
]

@mcp.tool()
def search_library_faq(question: str) -> str:
    """Search the library FAQ about hours, study rooms, events, and printing."""
    q = question.lower()
    hits = [answer for words, answer in LIBRARY_FAQ if any(w in q for w in words)]
    return "\n".join(hits) if hits else "No FAQ entry found. Suggest asking the front desk."

if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="0.0.0.0",
            port=int(os.getenv("PORT", 8080)))