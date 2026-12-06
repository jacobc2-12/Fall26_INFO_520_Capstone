import os
import httpx
import google.auth.transport.requests
import google.oauth2.id_token
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, StreamingResponse

COORD = os.environ["COORD_URL"]
app = FastAPI()

def token():
    return google.oauth2.id_token.fetch_id_token(
        google.auth.transport.requests.Request(), COORD)

@app.get("/")
def index():
    return FileResponse("index.html")

@app.post("/chat")
async def chat(req: Request):
    body = await req.json()
    sid, uid = body["session_id"], "demo-student"
    headers = {"Authorization": f"Bearer {token()}"}

    async def stream():
        async with httpx.AsyncClient(timeout=180) as c:
            await c.post(f"{COORD}/apps/coordinator/users/{uid}/sessions/{sid}",
                         headers=headers, json={})
            payload = {"app_name": "coordinator", "user_id": uid, "session_id": sid,
                       "new_message": {"role": "user", "parts": [{"text": body["text"]}]},
                       "streaming": False}
            async with c.stream("POST", f"{COORD}/run_sse",
                                headers=headers, json=payload) as r:
                async for chunk in r.aiter_raw():
                    yield chunk

    return StreamingResponse(stream(), media_type="text/event-stream")
