"""Safe, deterministic remediation decision logic. No cluster mutations."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Incident:
    service: str
    error_rate: float
    healthy_replicas: int
    desired_replicas: int

@dataclass(frozen=True)
class Decision:
    action: str
    reason: str

def decide(incident: Incident, *, max_replicas: int = 5) -> Decision:
    if not (0 <= incident.error_rate <= 1):
        return Decision("noop", "invalid error rate")
    if incident.desired_replicas < 1 or incident.healthy_replicas < 0:
        return Decision("noop", "invalid replica count")
    if incident.healthy_replicas < incident.desired_replicas:
        return Decision("investigate", "unhealthy replicas; require operator review")
    if incident.error_rate > 0.1 and incident.desired_replicas < max_replicas:
        return Decision("recommend_scale", "high error rate; verify capacity before scaling")
    return Decision("noop", "no safe remediation indicated")
