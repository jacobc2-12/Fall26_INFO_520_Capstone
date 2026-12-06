import os
import httpx
import google.auth.transport.requests
import google.oauth2.id_token
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.a2a.utils.agent_to_a2a import to_a2a

CAL_URL = os.environ["CAL_MCP_URL"]

class IdTokenAuth(httpx.Auth):
    """Adds a fresh Google ID token to every request to the MCP server."""
    def __init__(self, audience):
        self.audience = audience
    def auth_flow(self, request):
        token = google.oauth2.id_token.fetch_id_token(
            google.auth.transport.requests.Request(), self.audience)
        request.headers["Authorization"] = f"Bearer {token}"
        yield request

def cal_client(headers=None, timeout=None, auth=None):
    return httpx.AsyncClient(headers=headers, timeout=timeout,
                             auth=IdTokenAuth(CAL_URL), follow_redirects=True)

root_agent = Agent(
    model=os.environ["MODEL"],
    name="advising_agent",
    description="Reschedules advising meetings and answers degree questions.",
    instruction=("Use list_slots to find open times, then book_slot. "
                 "Never read or change grades."),
    tools=[McpToolset(connection_params=StreamableHTTPConnectionParams(
        url=f"{CAL_URL}/mcp", httpx_client_factory=cal_client))],
)

card = "agent-card.json" if os.path.exists("agent-card.json") else None
a2a_app = to_a2a(root_agent, port=8080, agent_card=card)
