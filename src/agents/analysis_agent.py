import json
from typing import Dict, Any, List
from src.utils.llm import call_llm
from src.utils.logger import log_event


class AnalysisAgent:
    """
    The Analysis Agent (Insight Pre-processor)
    -------------------------------------------------------
    - Takes dataset summary from DataAgent.
    - Converts it into a prompt understood by InsightAgent.
    - Computes initial reasoning such as:
        • ROAS up/down trend
        • CTR impact
        • Spend shift
        • Creative fatigue signals
    - Outputs structured "analysis package" for InsightAgent.
    """

    def __init__(self):
        self.last_analysis = None

    def analyze_summary(self, summary: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform pre-insight analysis based on summary.
        """
        weekly = summary["weekly"]

        roas_slope = weekly.get("roas_slope", 0)
        ctr_slope = weekly.get("ctr_slope", 0)
        top_campaigns = summary.get("top_campaigns", [])
        low_ctr_campaigns = summary.get("low_ctr_campaigns", [])
        creative_dist = summary.get("creative_type_dist", {})

        analysis = {
            "roas_trend": "declining" if roas_slope < 0 else "rising",
            "ctr_trend": "declining" if ctr_slope < 0 else "rising",
            "roas_slope": roas_slope,
            "ctr_slope": ctr_slope,
            "top_campaigns": top_campaigns,
            "low_ctr_campaigns": low_ctr_campaigns,
            "creative_distribution": creative_dist
        }

        self.last_analysis = analysis

        # log event
        log_event("analysis_agent", {
            "roas_slope": roas_slope,
            "ctr_slope": ctr_slope,
            "low_ctr_count": len(low_ctr_campaigns)
        })

        return analysis

    def format_for_insight_agent(self, analysis: Dict[str, Any]) -> str:
        """
        Convert analysis output into a structured prompt string.
        The InsightAgent expects a careful, layered prompt.
        """
        prompt = f"""
You are an Insight Generation Agent.

Dataset Analysis Summary:
- ROAS Trend: {analysis['roas_trend']}
- ROAS Slope Value: {analysis['roas_slope']}
- CTR Trend: {analysis['ctr_trend']}
- CTR Slope Value: {analysis['ctr_slope']}
- Number of Low CTR Campaigns: {len(analysis['low_ctr_campaigns'])}
- Creative Type Distribution: {analysis['creative_distribution']}

Top Spending Campaigns:
{json.dumps(analysis['top_campaigns'], indent=2)}

Low CTR Campaigns:
{json.dumps(analysis['low_ctr_campaigns'], indent=2)}

TASK:
Generate 3–5 hypotheses explaining WHY ROAS changed.

Follow this JSON format strictly:
[
  {{
    "id": "<unique-hypothesis-id>",
    "hypothesis_text": "<clear hypothesis>",
    "rationale": "<evidence-based explanation>",
    "required_evidence": ["metric_check_1", "metric_check_2"],
    "confidence_guess": "low/medium/high"
  }}
]

Respond ONLY with JSON.
"""

        log_event("analysis_agent_prompt", {"prompt_length": len(prompt)})
        return prompt
