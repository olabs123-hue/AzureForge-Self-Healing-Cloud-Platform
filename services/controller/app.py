"""Controller HTTP interface; remediation requires an explicit bearer token."""
import os
import secrets
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from .engine import RecoveryEngine
from .policy import Incident

app = FastAPI(title='AzureScale Recovery Controller')

class IncidentInput(BaseModel):
    service: str = Field(min_length=1, max_length=80, pattern=r'^[a-z0-9-]+$')
    error_rate: float = Field(ge=0, le=1)
    healthy_replicas: int = Field(ge=0)
    desired_replicas: int = Field(ge=1)

class NoopAdapter:
    def get_replicas(self, service):
        raise RuntimeError('No Kubernetes adapter configured')

if os.getenv('ENABLE_K8S', 'false').lower() == 'true':
    from .kubernetes_adapter import KubernetesAdapter
    adapter = KubernetesAdapter(namespace=os.getenv('K8S_NAMESPACE', 'azurescale'))
else:
    adapter = NoopAdapter()

engine = RecoveryEngine(adapter,
    allowed_services=filter(None, os.getenv('ALLOWED_SERVICES', 'azurescale-api').split(',')),
    max_replicas=int(os.getenv('MAX_REPLICAS', '5')),
    cooldown=int(os.getenv('COOLDOWN_SECONDS', '300')),
    dry_run=os.getenv('DRY_RUN', 'true').lower() != 'false')

@app.get('/healthz')
def health():
    return {'status': 'ok', 'dry_run': engine.dry_run}

@app.post('/incidents')
def process(item: IncidentInput, authorization: str | None = Header(default=None)):
    token = os.getenv('CONTROLLER_TOKEN')
    if not token or not authorization or not secrets.compare_digest(authorization, 'Bearer ' + token):
        raise HTTPException(401, 'Unauthorized')
    return engine.handle(Incident(**item.model_dump())).__dict__
