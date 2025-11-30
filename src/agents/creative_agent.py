# src/agents/creative_agent.py

from openai import OpenAI
from src.utils.logger import log_event

client = OpenAI()

class CreativeAgent:
    """
    Suggests new creative directions for ads based on insight reports.
    """

    def generate_creatives(self, insight_text: str) -> dict:
        try:
            log_event("Creative Agent generating new creative ideas...")

            prompt = f"""
You are a Meta Ads creative strategist.

Given this insight report:

{insight_text}

Suggest:
1. 3 new ad creative concepts
2. For each, include:
   - Hook line
   - Messaging angle
   - Visual theme
   - Audience targeting notes
"""

            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[{"role": "user", "content": prompt}]
            )

            ideas = response.choices[0].message["content"]

            log_event("Creative ideas generated.")

            return {
                "creative_recommendations": ideas
            }
        except Exception as e:
            log_event(f"CreativeAgent Error: {e}")
            return {"error": str(e)}

