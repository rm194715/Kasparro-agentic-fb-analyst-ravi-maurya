"""
Lightweight LLM wrapper helper.

Behavior:
- If OPENAI_API_KEY is set in the environment (or loaded via .env), it will call OpenAI's ChatCompletion.
- If the API key is missing, it returns a deterministic 'stub' response useful for local testing.

Functions:
- call_llm(prompt, system=None, model='gpt-4o-mini', temperature=0.2)
"""

import os
import json
from typing import Dict, Any, Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY") or os.environ.get("OPENAI_KEY")

# Try to import openai only if API key is present
_openai = None
if OPENAI_API_KEY:
    try:
        import openai as _openai
        _openai.api_key = OPENAI_API_KEY
    except Exception:
        _openai = None


def _stub_response(prompt: str) -> Dict[str, Any]:
    """
    Deterministic, safe stub for offline testing. Keeps outputs small and structured.
    """
    # Very small heuristic: if prompt asks for JSON, return a JSON-like dict
    lower = prompt.lower()
    if "hypothes" in lower or "hypothesis" in lower:
        return {
            "content": json.dumps([
                {
                    "id": "stub-h1",
                    "hypothesis_text": "CTR drop in key campaigns correlates with ROAS decline",
                    "rationale": "Average CTR last window dropped vs earlier window",
                    "required_evidence": ["compare_ctr_before_after", "check_spend_shift"],
                    "confidence_guess": "medium"
                }
            ], indent=2)
        }
    if "creativ" in lower:
        return {
            "content": json.dumps([
                {"campaign_name": "NewLaunch_C3",
                 "mean_ctr": 0.006,
                 "suggestions": [
                     {"type": "benefit", "headline": "Try the new model", "body": "Limited stock available", "cta": "Shop now", "rationale": "Short benefit-led"}
                 ]}
            ], indent=2)
        }
    # Default fallback
    return {"content": "STUB: Received prompt. No OPENAI_API_KEY configured. Use a real key to get real LLM output."}


def call_llm(prompt: str,
             system: Optional[str] = None,
             model: str = "gpt-4o-mini",
             temperature: float = 0.2,
             max_tokens: int = 512) -> Dict[str, Any]:
    """
    Call the LLM and return a dict with raw response and parsed content (if JSON).

    Returns:
        {
            "raw": <raw LLM payload or stub>,
            "content": <string - text response>,
            "json": <parsed JSON or None>
        }
    """
    if _openai is None:
        # offline stub
        stub = _stub_response(prompt)
        out = {"raw": stub, "content": stub.get("content"), "json": None}
        try:
            out["json"] = json.loads(out["content"])
        except Exception:
            out["json"] = None
        return out

    # If openai is available, call ChatCompletion API (ChatCompletion for compatibility)
    try:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        resp = _openai.ChatCompletion.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        # extract best text
        text = ""
        if "choices" in resp and len(resp["choices"]) > 0:
            text = resp["choices"][0]["message"]["content"]

        out = {"raw": resp, "content": text, "json": None}
        # attempt to parse JSON if the model returned JSON
        try:
            out["json"] = json.loads(text)
        except Exception:
            out["json"] = None
        return out

    except Exception as e:
        return {"raw": str(e), "content": f"ERROR calling OpenAI: {e}", "json": None}
