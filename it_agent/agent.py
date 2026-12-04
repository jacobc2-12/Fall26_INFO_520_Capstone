import os
import google.auth.transport.requests
import google.oauth2.id_token
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.a2a.utils.agent_to_a2a import to_a2a

TIX_URL = os.environ["TIX_MCP_URL"]  # https://ticket-mcp-....run.app

def tix_headers(context):
    token = google.oauth2.id_token.fetch_id_token(
        google.auth.transport.requests.Request(), TIX_URL)
    return {"Authorization": f"Bearer {token}"}

root_agent = Agent(
    model=os.environ["MODEL"],
    name="it_agent",
    description="Helps with Wi-Fi, passwords, and software problems, and opens IT tickets.",
    instruction=("Give one or two quick fixes first. If the problem remains, call "
                 "create_ticket with the student ID and a one-line summary, then "
                 "return the ticket ID. Use get_ticket_status when asked about a ticket."),
    tools=[McpToolset(
        connection_params=StreamableHTTPConnectionParams(url=f"{TIX_URL}/mcp"),
        header_provider=tix_headers)],
)

card = "agent-card.json" if os.path.exists("agent-card.json") else None
a2a_app = to_a2a(root_agent, port=8080, agent_card=card)