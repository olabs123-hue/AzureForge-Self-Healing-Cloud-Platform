# Testing and evidence
Run `python -m unittest discover -s tests -v`.
Run `python scripts/benchmark.py --requests 500 --concurrency 16` with local stack running.
Save raw JSON and environment details in a benchmark report before publishing performance metrics.
For a deliberate outage, use `python scripts/fault_injection.py stop-api --confirm-local`.
Restore using `python scripts/fault_injection.py restart-api --confirm-local`.
This is a local smoke-test, not a validated production chaos experiment.
No end-to-end throughput, recovery-time, or availability numbers are claimed in this repository.
