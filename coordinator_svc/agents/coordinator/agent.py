import os, re
import httpx
import google.auth.transport.requests
import google.oauth2.id_token
from google.genai import types
from google.adk.agents import Agent
from google.adk.models import LlmResponse
from google.adk.tools.agent_tool import AgentTool
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent, AGENT_CARD_WELL_KNOWN_PATH

class IdTokenAuth(httpx.Auth):
    """Adds a fresh Google ID token to every request to a helper agent."""
    def __init__(self, audience):
        self.audience = audience
    def auth_flow(self, request):
        token = google.oauth2.id_token.fetch_id_token(
            google.auth.transport.requests.Request(), self.audience)
        request.headers["Authorization"] = f"Bearer {token}"
        yield request

def helper(name, env, desc):
    url = os.environ[env]
    return RemoteA2aAgent(
        name=name, description=desc,
        agent_card=f"{url}{AGENT_CARD_WELL_KNOWN_PATH}",
        httpx_client=httpx.AsyncClient(timeout=60, auth=IdTokenAuth(url)))

HELPERS = [
    ("advising_agent", "ADVISING_URL", "Advising meetings and degree questions"),
    ("it_agent", "IT_URL", "Wi-Fi, passwords, software problems, IT tickets"),
    ("library_agent", "LIBRARY_URL", "Library hours, study rooms, events, printing"),
]
active = [helper(n, e, d) for n, e, d in HELPERS if os.environ.get(e)]

PRIVATE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b|\b[A-Z]\d{8}\b")

def safety_check(callback_context, llm_response):
    parts = llm_response.content.parts if llm_response.content else []
    text = "".join(p.text or "" for p in parts)
    if PRIVATE.search(text):
        return LlmResponse(content=types.Content(role="model", parts=[
            types.Part(text="I can't share that because it contains private data.")]))
    return None

root_agent = Agent(
    model=os.environ["MODEL"],
    name="coordinator",
    instruction=("Split the student's request into parts. For each part, call the helper "
                 "tool whose description fits, one call per part. When all helpers have "
                 "answered, combine their answers into one short reply. If no helper fits "
                 "a part, say that service is coming soon. Refuse requests about grades, "
                 "payments, or health records, and offer to open an IT ticket instead."),
    tools=[AgentTool(agent=h) for h in active],
    after_model_callback=safety_check,
)
