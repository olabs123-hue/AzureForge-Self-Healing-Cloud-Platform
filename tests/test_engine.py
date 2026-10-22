import unittest
from services.controller.engine import RecoveryEngine
from services.controller.policy import Incident

class Adapter:
    def __init__(self, ready=True):
        self.replicas = 2
        self.ready = ready
        self.actions = []
    def get_replicas(self, service): return self.replicas
    def scale(self, service, n):
        self.replicas = n
        self.actions.append(n)
    def verify(self, service, n): return self.ready

class EngineTests(unittest.TestCase):
    def setUp(self):
        self.adapter = Adapter()
        self.incident = Incident('azurescale-api', .3, 2, 2)
    def make(self, **kw):
        return RecoveryEngine(self.adapter, allowed_services=['azurescale-api'], **kw)
    def test_default_dry_run(self):
        self.assertEqual(self.make().handle(self.incident).status, 'dry_run')
        self.assertEqual(self.adapter.actions, [])
    def test_allowlist(self):
        self.assertEqual(self.make().handle(Incident('other', .3, 2, 2)).status, 'blocked')
    def test_recovery(self):
        self.assertEqual(self.make(dry_run=False).handle(self.incident).status, 'recovered')
        self.assertEqual(self.adapter.replicas, 3)
    def test_rollback(self):
        self.adapter.ready = False
        self.assertEqual(self.make(dry_run=False).handle(self.incident).status, 'rolled_back')
        self.assertEqual(self.adapter.actions, [3, 2])
    def test_cooldown(self):
        engine = self.make(dry_run=False, clock=lambda: 1000)
        engine.handle(self.incident)
        self.assertEqual(engine.handle(self.incident).status, 'blocked')
    def test_changed_state(self):
        self.adapter.replicas = 4
        self.assertEqual(self.make(dry_run=False).handle(self.incident).status, 'blocked')
