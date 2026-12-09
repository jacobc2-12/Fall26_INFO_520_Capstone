#!/bin/bash
# Sends each line of trial_questions.txt through the chat page once and records the results.
URL=https://student-coordinator-fi226jvm7q-uc.a.run.app/chat
echo "start: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
echo "number,http_status,total_seconds,bytes_received,question"
n=0
while IFS= read -r q || [ -n "$q" ]; do
  [ -z "$q" ] && continue
  n=$((n+1))
  body=$(python3 -c 'import json,sys; print(json.dumps({"session_id": sys.argv[1], "text": sys.argv[2]}))' "load-$n" "$q")
  out=$(curl -s -o /dev/null -w "%{http_code},%{time_total},%{size_download}" --max-time 240 -X POST "$URL" -H 'Content-Type: application/json' -d "$body")
  echo "$n,$out,\"$q\""
done < trial_questions.txt
echo "end: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
