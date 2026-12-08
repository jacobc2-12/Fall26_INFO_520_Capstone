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
    ("advising_agent", "ADVISING_URL",
     "Academic advising: booking or moving advising meetings, open advising slots, "
     "degree requirements, course planning, and registration questions."),
    ("it_agent", "IT_URL",
     "IT help desk for any technology question: Wi-Fi and network, passwords and "
     "accounts, email, Canvas and other campus systems, software, printing, laptops, "
     "phones and other devices, device repair, and local computer and phone repair shops (names, addresses, hours, contacts). Searches the IT knowledge base and can open IT tickets."),
    ("library_agent", "LIBRARY_URL",
     "Library: hours, study rooms, events, borrowing, printing in the library, and "
     "other library services. Searches the library knowledge base."),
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
    instruction=(
        "You route campus support questions to helper tools. Split the student's request "
        "into parts and call the helper whose description fits each part, one call per part. "
        "Any question about technology, computers, phones, networks, accounts, software, or device repair, including repair shop names and addresses, goes to "
        "it_agent. Any question about the library goes to library_agent. Any question about "
        "advising, courses, or degrees goes to advising_agent. When unsure between helpers, "
        "call the closest one rather than refusing. Only if a part clearly fits none of the "
        "helpers, say that service is coming soon. When the helpers answer, combine their "
        "answers into one short reply and keep any source document names they give. Refuse "
        "requests about grades, payments, or health records, and offer to open an IT ticket "
        "instead."),
    tools=[AgentTool(agent=h) for h in active],
    after_model_callback=safety_check,
)
