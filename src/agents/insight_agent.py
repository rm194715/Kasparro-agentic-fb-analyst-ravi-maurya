import json
from typing import Dict, Any, List
from src.utils.llm import call_llm
from src.utils.logger import log_event


class InsightAgent:
    """
    Insight Agent (LLM-based Hypothesis Generator)
    ----------------------------------------------------
    - Receives structured prompt from AnalysisAgent
    - Generates 3–5 hypotheses about why ROAS changed
    - Must follow strict JSON format
    - Logs all outputs for reproducibility
    - Includes reflection + retry logic for malformed JSON
    """

    def __init__(self, model="gpt-4o-mini", max_retries=2):
        self.model = model
        self.max_retries = max_retries

    def generate_hypotheses(self, prompt: str) -> List[Dict[str, Any]]:
        """
        Calls the LLM to generate hypotheses.
        Includes retry logic if JSON is invalid.
        """
        retries = 0

        while retries <= self.max_retries:
            log_event("insight_agent_prompt", {
                "attempt": retries,
                "prompt_length": len(prompt)
            })

            response = call_llm(prompt, model=self.model)

            try:
                hypotheses = json.loads(response)
                if isinstance(hypotheses, list):
                    log_event("insight_agent_output", {
                        "status": "success",
                        "num_hypotheses": len(hypotheses)
                    })
                    return hypotheses
            except Exception as e:
                log_event("insight_agent_json_error", {
                    "attempt": retries,
                    "error": str(e),
                    "raw_output": response[:500]
                })

            # Retry with reflection
            retries += 1
            prompt = (
                prompt
                + "\n\nThe previous response was invalid JSON. Fix the format and output only valid JSON."
            )

        # If all retries fail
        log_event("insight_agent_failure", {
            "status": "failed_after_retries"
        })
        return [{"error": "Could not generate valid JSON after retries"}]
