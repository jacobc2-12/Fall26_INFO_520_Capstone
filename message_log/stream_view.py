import json, sys
for line in open(sys.argv[1], encoding="utf-8"):
    time, _, data = line.partition(" data:")
    try:
        ev = json.loads(data)
    except Exception:
        continue
    who = ev.get("author", "?")
    for p in (ev.get("content") or {}).get("parts", []):
        if "functionCall" in p:
            print(f"{time}  {who}: calls {p['functionCall']['name']}")
        elif "functionResponse" in p:
            r = p["functionResponse"]
            print(f"{time}  {who}: answer from {r['name']}:\n    {json.dumps(r.get('response'))[:1500]}")
        elif p.get("text") and not p.get("thought"):
            print(f"{time}  {who}: says:\n    {p['text']}")
    print()
