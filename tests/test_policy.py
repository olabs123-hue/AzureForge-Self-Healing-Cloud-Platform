import unittest
from services.controller.policy import Incident, decide

class PolicyTests(unittest.TestCase):
    def test_recommends_scale(self):
        self.assertEqual(decide(Incident("api", 0.2, 2, 2)).action, "recommend_scale")
    def test_caps_scale(self):
        self.assertEqual(decide(Incident("api", 0.2, 5, 5)).action, "noop")
    def test_unhealthy_requires_review(self):
        self.assertEqual(decide(Incident("api", 0.2, 1, 2)).action, "investigate")
    def test_invalid_metrics(self):
        self.assertEqual(decide(Incident("api", -1, 2, 2)).action, "noop")

if __name__ == "__main__": unittest.main()
