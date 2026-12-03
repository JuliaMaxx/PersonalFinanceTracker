import collections
import json
import time
import urllib.request

counts = collections.Counter()
failures = 0
for sample in range(300):
    try:
        req = urllib.request.Request("http://web:8000/health/ready/", headers={"Connection": "close"})
        with urllib.request.urlopen(req, timeout=2) as response:
            data = json.load(response)
        counts[(data["pod"], data["version"])] += 1
        print(sample, data, flush=True)
    except Exception as exc:
        failures += 1
        print(sample, "FAILED", str(exc), flush=True)
    time.sleep(0.2)
print("backend_counts", dict(counts), "failures", failures, flush=True)
raise SystemExit(1 if failures else 0)
