import asyncio, subprocess
from google.adk.tools.mcp_tool import McpToolset, StreamableHTTPConnectionParams

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip()

KB = run(["gcloud", "run", "services", "describe", "kb-mcp",
          "--region=us-central1", "--format=value(status.url)"])
TOKEN = run(["gcloud", "auth", "print-identity-token"])

async def try_it(label, toolset):
    try:
        tools = await toolset.get_tools()
        print(label, "WORKS:", [t.name for t in tools])
    except Exception as e:
        print(label, "FAILED:", type(e).__name__, str(e)[:200])
    finally:
        await toolset.close()

async def main():
    await try_it("A) headers        ", McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=f"{KB}/mcp", headers={"Authorization": f"Bearer {TOKEN}"})))
    await try_it("B) header_provider", McpToolset(
        connection_params=StreamableHTTPConnectionParams(url=f"{KB}/mcp"),
        header_provider=lambda ctx: {"Authorization": f"Bearer {TOKEN}"}))

asyncio.run(main())
