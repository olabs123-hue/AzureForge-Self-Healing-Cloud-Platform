# Deployment instructions

## Local
Run `docker compose up --build -d`, then `curl http://localhost:8080/healthz`.
Use `docker compose logs -f` to troubleshoot. Prometheus: http://localhost:9090.
Grafana: http://localhost:3000 (set GRAFANA_ADMIN_PASSWORD in .env).

## Kubernetes
Build/push API image to your own registry, replace image placeholder in `infra/k8s/base.yaml`,
then `kubectl apply -f infra/k8s/base.yaml`. For testing: `kubectl -n azurescale port-forward svc/azurescale-api 8080:80`.
The RBAC is prepared for a controller but no controller Deployment is installed by default.
Deploy the controller image separately with the provided service account only after verifying
Prometheus access, resource limits, and the required manual approval process.

## Azure (costs money)
Login using `az login`, select subscription, then run `terraform -chdir=infra/terraform init` and
`terraform -chdir=infra/terraform plan -var 'ssh_public_key=ssh-ed25519 ...'`.
Review cost and plan carefully before `apply`. A globally unique prefix is needed for ACR.
AKS, registry, and networking are billable. Run `terraform destroy` when finished.
PostgreSQL, Kafka, Redis, Azure OpenAI, Key Vault, and production secret wiring are NOT provisioned
by this Terraform module; use managed services or deploy and secure them separately.
