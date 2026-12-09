import json, subprocess, statistics, sys

window = sys.argv[1] if len(sys.argv) > 1 else "90m"
q = 'resource.type="cloud_run_revision" AND logName:"run.googleapis.com%2Frequests"'
raw = subprocess.run(["gcloud", "logging", "read", q, "--format=json",
                      "--limit=5000", f"--freshness={window}"],
                     capture_output=True, text=True, check=True).stdout
rows = {}
for e in json.loads(raw or "[]"):
    r = e.get("httpRequest", {})
    if "latency" not in r:
        continue
    svc = e["resource"]["labels"]["service_name"]
    rows.setdefault(svc, []).append((
        float(r["latency"].rstrip("s")) * 1000,
        int(r.get("requestSize", 0) or 0),
        int(r.get("responseSize", 0) or 0),
        int(r.get("status", 0) or 0)))

order = ["student-coordinator", "coordinator", "advising-agent", "it-agent",
         "library-agent", "calendar-mcp", "ticket-mcp", "kb-mcp"]
print(f"Window: last {window}")
print(f"{'service':20} {'msgs':>5} {'avg ms':>8} {'p95 ms':>8} {'max ms':>8} "
      f"{'avg req B':>9} {'avg resp B':>10} {'errors':>6}")
for svc in order + [s for s in rows if s not in order]:
    if svc not in rows:
        continue
    v = rows[svc]
    ms = sorted(x[0] for x in v)
    p95 = ms[min(len(ms) - 1, int(0.95 * len(ms)))]
    errors = sum(1 for x in v if x[3] >= 400)
    print(f"{svc:20} {len(v):5} {statistics.mean(ms):8.0f} {p95:8.0f} {ms[-1]:8.0f} "
          f"{statistics.mean(x[1] for x in v):9.0f} {statistics.mean(x[2] for x in v):10.0f} {errors:6}")
