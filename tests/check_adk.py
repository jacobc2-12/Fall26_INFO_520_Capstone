import inspect
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent

params = inspect.signature(RemoteA2aAgent.__init__).parameters
print("All arguments:", list(params))
print("HTTP client argument:", [p for p in params if "http" in p.lower()])
