# Operations
## Local
`docker compose up --build -d` starts the API, Kafka, PostgreSQL, worker, Redis, Prometheus and controller.
`docker compose ps` verifies readiness; `curl http://localhost:8080/healthz` checks API.
`curl http://localhost:9090/targets` shows Prometheus targets.
`python -m unittest discover -s tests -v` runs policy and recovery tests.
`python benchmarks/load.py --requests 1000 --concurrency 20` prints measured HTTP load data.
## Kubernetes (requires kubectl and cluster)
Build/tag/push API and controller images, update image fields in `infra/kubernetes/base.yaml`, then:
`kubectl create namespace azurescale`
`kubectl -n azurescale create secret generic controller-auth --from-literal=token=REPLACE_WITH_LONG_RANDOM_TOKEN`
`kubectl apply -f infra/kubernetes/base.yaml`
`kubectl -n azurescale port-forward service/azurescale-api 8080:8080`
`kubectl -n azurescale port-forward service/recovery-controller 8090:8090`
Controller starts in DRY_RUN. Only in an isolated test cluster, deliberately change DRY_RUN to false after reviewing RBAC and safeguards.
## Azure
Terraform in `infra/terraform` provisions a demo AKS cluster and container registry. Requires Azure subscription, CLI authentication, and budget. `terraform init && terraform plan -var subscription_id=...`; inspect costs before `terraform apply`.
## Chaos test (isolated test cluster only)
Scale the test deployment down, watch readiness and recovery logs, submit a synthetic incident to the controller with auth, then check status and rollback. Never run fault injection against shared or production clusters.

## Kafka ingestion smoke test
With Compose running: `docker compose exec worker python publish_demo.py`. Query the `incidents` table using `docker compose exec postgres psql -U azurescale -d azurescale -c 'SELECT event_id,service,severity FROM incidents;'`. This smoke test has not been executed here.
