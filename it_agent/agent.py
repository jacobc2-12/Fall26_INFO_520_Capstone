import os
import httpx
import google.auth.transport.requests
import google.oauth2.id_token
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.a2a.utils.agent_to_a2a import to_a2a

TIX_URL = os.environ["TIX_MCP_URL"]
KB_URL = os.environ["KB_MCP_URL"]

class IdTokenAuth(httpx.Auth):
    """Adds a fresh Google ID token to every request to an MCP server."""
    def __init__(self, audience):
        self.audience = audience
    def auth_flow(self, request):
        token = google.oauth2.id_token.fetch_id_token(
            google.auth.transport.requests.Request(), self.audience)
        request.headers["Authorization"] = f"Bearer {token}"
        yield request

def client_for(url):
    def factory(headers=None, timeout=None, auth=None):
        return httpx.AsyncClient(headers=headers, timeout=timeout,
                                 auth=IdTokenAuth(url), follow_redirects=True)
    return factory

root_agent = Agent(
    model=os.environ["MODEL"],
    name="it_agent",
    description="Helps with Wi-Fi, passwords, software, and device problems, and opens IT tickets.",
    instruction=("First call search_it_documents and give the student the fix it finds, "
                 "naming the source document. If the documents do not solve it, or the "
                 "student says the problem remains, call create_ticket with the student ID "
                 "and a one-line summary, then return the ticket ID. Use get_ticket_status "
                 "when asked about a ticket."),
    tools=[
        McpToolset(connection_params=StreamableHTTPConnectionParams(
            url=f"{KB_URL}/mcp", httpx_client_factory=client_for(KB_URL)),
            tool_filter=["search_it_documents"]),
        McpToolset(connection_params=StreamableHTTPConnectionParams(
            url=f"{TIX_URL}/mcp", httpx_client_factory=client_for(TIX_URL))),
    ],
)

card = "agent-card.json" if os.path.exists("agent-card.json") else None
a2a_app = to_a2a(root_agent, port=8080, agent_card=card)
