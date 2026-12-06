import asyncio, subprocess, httpx
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip()

KB = run(["gcloud", "run", "services", "describe", "kb-mcp",
          "--region=us-central1", "--format=value(status.url)"])
TOKEN = run(["gcloud", "auth", "print-identity-token"])

class TokenAuth(httpx.Auth):
    def auth_flow(self, request):
        request.headers["Authorization"] = f"Bearer {TOKEN}"
        yield request

def client_factory(headers=None, timeout=None, auth=None):
    return httpx.AsyncClient(headers=headers, timeout=timeout,
                             auth=TokenAuth(), follow_redirects=True)

async def main():
    ts = McpToolset(connection_params=StreamableHTTPConnectionParams(
        url=f"{KB}/mcp", httpx_client_factory=client_factory))
    try:
        print("C) client factory WORKS:", [t.name for t in await ts.get_tools()])
    except Exception as e:
        print("C) client factory FAILED:", type(e).__name__, str(e)[:200])
    finally:
        await ts.close()

asyncio.run(main())
