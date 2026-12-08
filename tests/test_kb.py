import asyncio, subprocess
from fastmcp import Client

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip()

URL = run(["gcloud", "run", "services", "describe", "kb-mcp",
           "--region=us-central1", "--format=value(status.url)"]) + "/mcp"
TOKEN = run(["gcloud", "auth", "print-identity-token"])

async def main():
    async with Client(URL, auth=TOKEN) as c:
        print("TOOLS:", [t.name for t in await c.list_tools()])
        print("FAQ:", await c.call_tool("search_library_documents",
              {"question": "When does the library close on Friday?"}))

asyncio.run(asyncio.wait_for(main(), timeout=90))