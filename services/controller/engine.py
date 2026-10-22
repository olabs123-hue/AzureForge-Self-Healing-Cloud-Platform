"""Policy-gated Kubernetes remediation; dry-run unless explicitly enabled."""
from dataclasses import dataclass
from datetime import datetime, timezone
import os
import time
from .policy import Incident, decide

@dataclass
class Settings:
    namespace: str = "azurescale"
    allowed_deployments: tuple = ("azurescale-api",)
    max_replicas: int = 5
    cooldown_seconds: int = 300
    execute: bool = False

class Controller:
    def __init__(self, settings=None, client=None, clock=None):
        self.settings = settings or Settings()
        self.client = client
        self.clock = clock or time.monotonic
        self.last_action = {}

    def evaluate(self, deployment, incident):
        if deployment not in self.settings.allowed_deployments:
            return {"action": "noop", "reason": "deployment not allowlisted"}
        decision = decide(incident, max_replicas=self.settings.max_replicas)
        if decision.action != "recommend_scale":
            return {"action": decision.action, "reason": decision.reason}
        if self.clock() - self.last_action.get(deployment, float("-inf")) < self.settings.cooldown_seconds:
            return {"action": "noop", "reason": "cooldown active"}
        target = incident.desired_replicas + 1
        if not self.settings.execute:
            return {"action": "dry_run_scale", "replicas": target, "reason": decision.reason}
        if self.client is None:
            raise RuntimeError("Kubernetes client required for execution")
        self.client.patch_namespaced_deployment_scale(
            name=deployment, namespace=self.settings.namespace,
            body={"spec": {"replicas": target}})
        self.last_action[deployment] = self.clock()
        return {"action": "scaled", "replicas": target, "reason": decision.reason}

    def rollback(self, deployment, previous_replicas):
        if not self.settings.execute or self.client is None:
            return {"action": "dry_run_rollback", "replicas": previous_replicas}
        if deployment not in self.settings.allowed_deployments or not 1 <= previous_replicas <= self.settings.max_replicas:
            return {"action": "noop", "reason": "unsafe rollback target"}
        self.client.patch_namespaced_deployment_scale(name=deployment, namespace=self.settings.namespace,
             body={"spec": {"replicas": previous_replicas}})
        return {"action": "rolled_back", "replicas": previous_replicas}

@dataclass(frozen=True)
class RecoveryResult:
    status: str
    reason: str = ""

class RecoveryEngine:
    """Adapter-based verified remediation for deterministic unit testing."""
    def __init__(self, adapter, allowed_services=(), dry_run=True, clock=None, cooldown_seconds=300):
        self.adapter = adapter
        self.allowed_services = set(allowed_services)
        self.dry_run = dry_run
        self.clock = clock or time.monotonic
        self.cooldown_seconds = cooldown_seconds
        self.last_action = {}

    def handle(self, incident):
        service = incident.service
        if service not in self.allowed_services:
            return RecoveryResult('blocked', 'not allowlisted')
        decision = decide(incident)
        if decision.action != 'recommend_scale':
            return RecoveryResult('blocked', decision.reason)
        if self.adapter.get_replicas(service) != incident.desired_replicas:
            return RecoveryResult('blocked', 'state changed')
        if self.clock() - self.last_action.get(service, float('-inf')) < self.cooldown_seconds:
            return RecoveryResult('blocked', 'cooldown')
        if self.dry_run:
            return RecoveryResult('dry_run')
        self.last_action[service] = self.clock()
        previous = incident.desired_replicas
        self.adapter.scale(service, previous + 1)
        if self.adapter.verify(service, previous + 1):
            return RecoveryResult('recovered')
        self.adapter.scale(service, previous)
        return RecoveryResult('rolled_back')
