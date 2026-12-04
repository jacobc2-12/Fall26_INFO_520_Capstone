from google import genai

PROJECT = "info520-capstone-jacob-stevens"
MODELS = ["gemini-3.6-flash", "gemini-3.8-flash", "gemini-flash-latest"]

for loc in ["global", "us-central1"]:
    client = genai.Client(vertexai=True, project=PROJECT, location=loc)
    for m in MODELS:
        try:
            reply = client.models.generate_content(model=m, contents="Say OK")
            print(f"WORKS   {loc:12} {m}")
        except Exception as e:
            print(f"FAILED  {loc:12} {m}  ({str(e)[:60]})")