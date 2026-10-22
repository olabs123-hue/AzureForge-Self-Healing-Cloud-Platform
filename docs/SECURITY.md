# Safety and threat model
- All controller actions default to dry-run. Explicit `AZURESCALE_EXECUTE=true` is required for mutation.
- Restrict deployment names, namespace, replica ceiling, and cooldown. RBAC is namespace-scoped.
- AI suggestions never trigger cluster actions. Treat incident evidence as untrusted input.
- Never put production credentials in Git; use workload identity / secret management.
- Local Compose password is for local development only; do not expose Kafka or Postgres publicly.
- Review Terraform changes and Azure cost estimates before provisioning.
- A production controller requires rollback verification, audit logging, leader election, rate limits,
  authenticated alert ingestion, and operator approvals. These are not implemented yet.
