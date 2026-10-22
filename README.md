# AzureScale — Distributed Cloud Reliability Engineering Lab

A portfolio-grade engineering lab combining a C++20 HTTP service, Kafka-to-PostgreSQL incident ingestion,
policy-gated Kubernetes remediation, monitoring, and optional Azure OpenAI diagnostics.

**Status: implementation + unit-tested components, not production validated.** No claims of Azure deployment,
end-to-end load-test performance, automatic rollback verification, or operational SLO attainment.

## Architecture
```text
HTTP clients -> C++20 API -> Prometheus -> Python monitor -> Policy engine -> [dry run | Kubernetes scale API]
Kafka incidents -> Python worker -> PostgreSQL
Incident JSON -> diagnostics CLI -> deterministic guidance + optional Azure OpenAI suggestion
Grafana -> Prometheus
```

## Run locally
Requirements: Docker Compose and Python 3.10+.
```bash
cp .env.example .env
# Edit .env before sharing any ports beyond localhost.
docker compose up --build -d
curl http://localhost:8080/healthz
python -m unittest discover -s tests -v
python scripts/benchmark.py --requests 500 --concurrency 16
```
Prometheus at `localhost:9090`, Grafana at `localhost:3000` (configure Prometheus as `http://prometheus:9090`).
Worker creates the `incidents` table and ingests Kafka `incidents` topic events. Produce sample events
with a Kafka CLI inside the broker or your preferred Kafka producer.

## Diagnostic CLI
```bash
echo '{"kind":"high_latency","evidence":{"p99_ms":450}}' | python -m services.diagnostics.cli
```
Without Azure credentials, the diagnostics CLI returns deterministic advice. For optional AI suggestions,
install `pip install -r services/diagnostics/requirements.txt` and set
`AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, and `AZURE_OPENAI_DEPLOYMENT`.
No AI suggestion is automatically executed.

## Kubernetes and Azure
See [deployment guide](docs/DEPLOYMENT.md), [security notes](docs/SECURITY.md), and
[testing/evidence](docs/TESTING.md). Terraform provisions an AKS cluster and ACR only; it is
not a full production deployment. AKS may incur costs.

## Design limitations
- C++ HTTP server currently handles connections serially, not asynchronously; high-throughput claims require further engineering.
- Controller policy can scale an allowlisted deployment, but production-grade verification/rollback orchestration is unfinished.
- Monitoring loop is provided as an entrypoint; controller deployment is intentionally manual.
- Kafka producer, cache integration, tracing, and distributed load balancing are not yet implemented.
- CI checks Python unit tests and C++ compilation; full integration tests require Docker.

## Project layout
- `services/api`: C++20 Boost.Asio API
- `services/worker`: Kafka/PostgreSQL idempotent consumer
- `services/controller`: deterministic policy, gated remediation, monitor
- `services/diagnostics`: incident classifier and optional AI suggestions
- `infra/k8s`: API Deployment, Service, RBAC
- `infra/terraform`: Azure resource group, ACR, AKS
- `infra/monitoring`: Prometheus configuration
- `scripts`: local benchmark and opt-in fault injection
- `tests`: unit tests

## Evidence policy
Only put performance numbers on your CV after running the full system and saving reproducible raw results.
