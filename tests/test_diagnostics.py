import unittest
from services.diagnostics.diagnose import diagnose

class TestDiagnostics(unittest.TestCase):
    def test_known(self):
        result = diagnose({"kind":"high_latency", "evidence":{"p99_ms":500}})
        self.assertEqual(result["classification"], "high_latency")
        self.assertTrue(result["requires_operator_review"])
    def test_unknown(self):
        self.assertEqual(diagnose({"kind":"arbitrary"})["recommendation"], "manual_review")
    def test_ai_failure_falls_back(self):
        class Bad:
            class chat:
                class completions:
                    @staticmethod
                    def create(**kw): raise RuntimeError("offline")
        import os
        os.environ["AZURE_OPENAI_DEPLOYMENT"]="demo"
        self.assertFalse(diagnose({"kind":"high_error_rate"}, Bad())["ai_used"])

if __name__ == "__main__": unittest.main()
