import asyncio
from fastmcp import Client

async def main():
    async with Client("http://127.0.0.1:8080/mcp") as c:
        print(await c.list_tools())
        print(await c.call_tool("list_slots", {"week": "2026-W48"}))

asyncio.run(main())
Vertex