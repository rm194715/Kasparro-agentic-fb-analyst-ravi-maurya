import unittest
from src.agents.evaluator_agent import EvaluatorAgent

class TestEvaluatorAgent(unittest.TestCase):

    def setUp(self):
        self.agent = EvaluatorAgent()
        self.sample_hypotheses = [
            {
                "id": "h1",
                "hypothesis_text": "CTR drop led to ROAS decline",
                "rationale": "Clicks decreasing while spend increasing",
                "required_evidence": ["ctr_down", "spend_up"],
                "confidence_guess": "medium"
            },
            {
                "id": "h2",
                "hypothesis_text": "Audience saturation causing low engagement",
                "rationale": "Impressions high but conversions low",
                "required_evidence": ["impressions_up", "purchases_flat"],
                "confidence_guess": "medium"
            }
        ]

        self.sample_summary = {
            "weekly": {
                "roas_slope": -0.1,
                "ctr_slope": -0.02
            }
        }

    def test_evaluate(self):
        evaluated = self.agent.evaluate(self.sample_hypotheses, self.sample_summary)
        self.assertIsInstance(evaluated, list)
        self.assertEqual(len(evaluated), 2)
        for h in evaluated:
            self.assertIn("confidence", h)
            self.assertIn("hypothesis_text", h)


if __name__ == "__main__":
    unittest.main()

