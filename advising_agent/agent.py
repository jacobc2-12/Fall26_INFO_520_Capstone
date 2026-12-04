import os
import google.auth.transport.requests
import google.oauth2.id_token
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams
from google.adk.a2a.utils.agent_to_a2a import to_a2a

CAL_URL = os.environ["CAL_MCP_URL"]  # https://calendar-mcp-....run.app

def cal_headers(context):
    token = google.oauth2.id_token.fetch_id_token(
        google.auth.transport.requests.Request(), CAL_URL)
    return {"Authorization": f"Bearer {token}"}

root_agent = Agent(
    model=os.environ["MODEL"],
    name="advising_agent",
    description="Reschedules advising meetings and answers degree questions.",
    instruction=("Use list_slots to find open times, then book_slot. "
                 "Never read or change grades."),
    tools=[McpToolset(
        connection_params=StreamableHTTPConnectionParams(url=f"{CAL_URL}/mcp"),
        header_provider=cal_headers)],
)

card = "agent-card.json" if os.path.exists("agent-card.json") else None
a2a_app = to_a2a(root_agent, port=8080, agent_card=card)