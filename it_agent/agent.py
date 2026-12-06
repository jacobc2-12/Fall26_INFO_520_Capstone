import os
import httpx
import google.auth.transport.requests
import google.oauth2.id_token
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.a2a.utils.agent_to_a2a import to_a2a

TIX_URL = os.environ["TIX_MCP_URL"]

class IdTokenAuth(httpx.Auth):
    """Adds a fresh Google ID token to every request to the MCP server."""
    def __init__(self, audience):
        self.audience = audience
    def auth_flow(self, request):
        token = google.oauth2.id_token.fetch_id_token(
            google.auth.transport.requests.Request(), self.audience)
        request.headers["Authorization"] = f"Bearer {token}"
        yield request

def tix_client(headers=None, timeout=None, auth=None):
    return httpx.AsyncClient(headers=headers, timeout=timeout,
                             auth=IdTokenAuth(TIX_URL), follow_redirects=True)

root_agent = Agent(
    model=os.environ["MODEL"],
    name="it_agent",
    description="Helps with Wi-Fi, passwords, and software problems, and opens IT tickets.",
    instruction=("Give one or two quick fixes first. If the problem remains, call "
                 "create_ticket with the student ID and a one-line summary, then "
                 "return the ticket ID. Use get_ticket_status when asked about a ticket."),
    tools=[McpToolset(connection_params=StreamableHTTPConnectionParams(
        url=f"{TIX_URL}/mcp", httpx_client_factory=tix_client))],
)

card = "agent-card.json" if os.path.exists("agent-card.json") else None
a2a_app = to_a2a(root_agent, port=8080, agent_card=card)
