import os
import httpx
import google.auth.transport.requests
import google.oauth2.id_token
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.a2a.utils.agent_to_a2a import to_a2a

KB_URL = os.environ["KB_MCP_URL"]

class IdTokenAuth(httpx.Auth):
    """Adds a fresh Google ID token to every request to the MCP server."""
    def __init__(self, audience):
        self.audience = audience
    def auth_flow(self, request):
        token = google.oauth2.id_token.fetch_id_token(
            google.auth.transport.requests.Request(), self.audience)
        request.headers["Authorization"] = f"Bearer {token}"
        yield request

def kb_client(headers=None, timeout=None, auth=None):
    return httpx.AsyncClient(headers=headers, timeout=timeout,
                             auth=IdTokenAuth(KB_URL), follow_redirects=True)

root_agent = Agent(
    model=os.environ["MODEL"],
    name="library_agent",sa-it@info520-capstone-jacob-stevens.iam.gserviceaccount.com
    description="Answers questions about library hours, study rooms, events, and printing.",
    instruction=("Always call search_library_faq before answering. Answer only from "
                 "what it returns. If nothing is found, suggest the front desk."),
    tools=[McpToolset(connection_params=StreamableHTTPConnectionParams(
        url=f"{KB_URL}/mcp", httpx_client_factory=kb_client))],
)

card = "agent-card.json" if os.path.exists("agent-card.json") else None
a2a_app = to_a2a(root_agent, port=8080, agent_card=card)
