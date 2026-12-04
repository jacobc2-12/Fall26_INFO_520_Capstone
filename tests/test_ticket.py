import asyncio, subprocess
from fastmcp import Client

URL = "https://ticket-mcp-fi226jvm7q-uc.a.run.app/mcp"
TOKEN = subprocess.run(["gcloud", "auth", "print-identity-token"],
                       capture_output=True, text=True, check=True).stdout.strip()

async def main():
    async with Client(URL, auth=TOKEN) as c:
        tools = await c.list_tools()
        print("TOOLS:", [t.name for t in tools])
        created = await c.call_tool("create_ticket", {
            "student_id": "demo-001",
            "summary": "Laptop cannot connect to campus Wi-Fi"})
        print("CREATED:", created)

asyncio.run(asyncio.wait_for(main(), timeout=90))