import unittest
from services.controller.engine import Controller, Settings
from services.controller.policy import Incident

class FakeClient:
    def __init__(self): self.calls = []
    def patch_namespaced_deployment_scale(self, **kw): self.calls.append(kw)

class TestController(unittest.TestCase):
    def setUp(self): self.incident = Incident("azurescale-api", .2, 2, 2)
    def test_default_dry_run(self):
        self.assertEqual(Controller().evaluate("azurescale-api", self.incident)["action"], "dry_run_scale")
    def test_allowlist(self):
        self.assertEqual(Controller().evaluate("other", self.incident)["action"], "noop")
    def test_scale_and_cooldown(self):
        fake = FakeClient()
        c = Controller(Settings(execute=True), fake, clock=lambda: 1000)
        self.assertEqual(c.evaluate("azurescale-api", self.incident)["action"], "scaled")
        self.assertEqual(c.evaluate("azurescale-api", self.incident)["reason"], "cooldown active")
        self.assertEqual(len(fake.calls), 1)
    def test_replica_cap(self):
        incident = Incident("azurescale-api", .3, 5, 5)
        self.assertEqual(Controller().evaluate("azurescale-api", incident)["action"], "noop")
    def test_rollback_dry_run(self):
        self.assertEqual(Controller().rollback("azurescale-api", 2)["action"], "dry_run_rollback")
    def test_rollback_invalid(self):
        c = Controller(Settings(execute=True), FakeClient())
        self.assertEqual(c.rollback("other", 2)["action"], "noop")

if __name__ == "__main__": unittest.main()
