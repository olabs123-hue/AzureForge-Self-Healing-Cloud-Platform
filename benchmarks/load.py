"""Reproducible stdlib HTTP load test; not a published benchmark result."""
import argparse
import concurrent.futures
import json
import statistics
import time
import urllib.request

def one(url):
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            ok = resp.status == 200
    except Exception:
        ok = False
    return ok, (time.perf_counter() - start) * 1000

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', default='http://localhost:8080/healthz')
    parser.add_argument('--requests', type=int, default=1000)
    parser.add_argument('--concurrency', type=int, default=20)
    args = parser.parse_args()
    started = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        samples = list(pool.map(one, [args.url] * args.requests))
    duration = time.perf_counter() - started
    latencies = sorted(t for _, t in samples)
    output = {'requests': len(samples), 'successful': sum(ok for ok, _ in samples),
              'duration_seconds': round(duration, 3), 'requests_per_second': round(len(samples) / duration, 2),
              'p50_ms': round(statistics.median(latencies), 2),
              'p99_ms': round(latencies[min(len(latencies)-1, int(.99 * len(latencies)))], 2)}
    print(json.dumps(output, indent=2))
if __name__ == '__main__': main()
