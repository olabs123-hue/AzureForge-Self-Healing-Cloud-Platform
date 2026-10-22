"""Basic local HTTP load test; records actual observations, not fabricated metrics."""
import argparse
import concurrent.futures
import json
import statistics
import time
import urllib.request

p = argparse.ArgumentParser()
p.add_argument("--url", default="http://localhost:8080/healthz")
p.add_argument("--requests", type=int, default=500)
p.add_argument("--concurrency", type=int, default=16)
a = p.parse_args()
if a.requests < 1 or not 1 <= a.concurrency <= 128: p.error("invalid load parameters")
def request(_):
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(a.url, timeout=3) as response:
            ok = response.status == 200
    except Exception:
        ok = False
    return ok, (time.perf_counter()-start)*1000
start = time.perf_counter()
with concurrent.futures.ThreadPoolExecutor(max_workers=a.concurrency) as pool:
    result = list(pool.map(request, range(a.requests)))
elapsed = time.perf_counter()-start
latencies = sorted(t for ok,t in result if ok)
print(json.dumps({"requests":a.requests, "successes":len(latencies), "failures":a.requests-len(latencies),
  "duration_seconds":round(elapsed,3), "requests_per_second":round(a.requests/elapsed,2),
  "p50_ms":round(latencies[int((len(latencies)-1)*.50)],2) if latencies else None,
  "p99_ms":round(latencies[int((len(latencies)-1)*.99)],2) if latencies else None}, indent=2))
