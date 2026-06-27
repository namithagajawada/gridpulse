"""
Pluggable LLM client.

GridPulse never hard-codes a single AI vendor. The Planner and every
specialized agent talk to this one interface; swapping providers is a
one-line .env change (LLM_PROVIDER=groq|gemini|ollama|mock).

This is intentional for the hackathon brief's "reusable / extensible
framework" requirement: new providers are added by writing one method,
not by touching agent code.
"""
from __future__ import annotations
import os
import json
import httpx
from app.config import settings


class LLMClient:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER

    async def complete(self, system: str, user: str, json_mode: bool = False) -> str:
        """Returns raw text completion. json_mode hints the provider/prompt
        to return strictly valid JSON (agents parse it themselves)."""
        if self.provider == "groq":
            return await self._groq(system, user, json_mode)
        if self.provider == "gemini":
            return await self._gemini(system, user, json_mode)
        if self.provider == "ollama":
            return await self._ollama(system, user, json_mode)
        return self._mock(system, user, json_mode)

    # ---------------- providers ----------------

    async def _groq(self, system, user, json_mode):
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {settings.GROQ_API_KEY}"}
        payload = {
            "model": settings.GROQ_MODEL,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": 0.3,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]

    async def _gemini(self, system, user, json_mode):
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
        )
        payload = {
            "contents": [{"parts": [{"text": f"{system}\n\n{user}"}]}],
            "generationConfig": {"temperature": 0.3},
        }
        if json_mode:
            payload["generationConfig"]["response_mime_type"] = "application/json"
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(url, json=payload)
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]

    async def _ollama(self, system, user, json_mode):
        url = f"{settings.OLLAMA_BASE_URL}/api/chat"
        payload = {
            "model": settings.OLLAMA_MODEL,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "stream": False,
        }
        if json_mode:
            payload["format"] = "json"
        async with httpx.AsyncClient(timeout=60) as client:
            r = await client.post(url, json=payload)
            r.raise_for_status()
            return r.json()["message"]["content"]

    def _mock(self, system: str, user: str, json_mode: bool) -> str:
        """
        Zero-dependency rule-based stand-in so the *entire* pipeline runs
        end-to-end with no API key and no internet. It looks at keywords in
        the prompt and returns a plausible structured response. Swap to a
        real provider for genuinely model-driven reasoning; the agent code
        doesn't change either way.
        """
        text = user.lower()
        sys_l = system.lower()
        if not json_mode:
            return "Mock LLM response: no provider configured. Set LLM_PROVIDER in .env for real reasoning."

        if "sentiment" in sys_l and "urgency" in sys_l:
            sentiment = "negative" if any(w in text for w in ["issue", "delay", "frustrat", "competitor", "switch", "cancel", "outage"]) else \
                        "positive" if any(w in text for w in ["great", "happy", "expand", "grow", "renew", "thank"]) else "neutral"
            urgency = "high" if any(w in text for w in ["urgent", "asap", "immediately", "outage", "down", "escalat"]) else "medium"
            return json.dumps({
                "sentiment": sentiment,
                "urgency": urgency,
                "key_issues": _grab_phrases(text, ["issue", "delay", "outage", "complaint", "downtime"]),
                "requests": _grab_phrases(text, ["request", "need", "would like", "asked"]),
                "business_intent": _grab_phrases(text, ["expand", "renew", "upgrade", "cancel", "switch"]),
            })

        if "reasoning layer" in sys_l or "priority_axis" in sys_l:
            return json.dumps({
                "situation_summary": "Mixed signals: at least one risk and/or opportunity surfaced from the interaction.",
                "priority_axis": "risk_first" if "risk" in text else "growth_first",
            })

        if "risk analyst" in sys_l:
            risky = any(w in text for w in ["competitor", "cancel", "switch", "delay", "outage", "complain", "frustrat"])
            return json.dumps({
                "risks": ([{
                    "type": "Churn Risk",
                    "severity": "high" if "competitor" in text or "cancel" in text else "medium",
                    "evidence": "Negative sentiment / competitor or cancellation language detected in interaction.",
                }] if risky else [])
                + ([{
                    "type": "Escalation Risk",
                    "severity": "high",
                    "evidence": "Outage or repeated unresolved issue language detected.",
                }] if any(w in text for w in ["outage", "down", "again", "still not", "multiple times"]) else [])
            })

        if "opportunit" in sys_l:
            grow = any(w in text for w in ["expand", "new site", "additional", "scaling", "grow", "more sites", "second location"])
            return json.dumps({
                "opportunities": [{
                    "type": "Expansion Opportunity",
                    "evidence": "Customer mentioned growth, new sites, or scaling needs.",
                    "estimated_impact": "Medium-High",
                }] if grow else []
            })

        if "recommend" in sys_l:
            return json.dumps({"recommendations": []})

        if "explain" in sys_l:
            return json.dumps({"explanation": "Generated from detected risk/opportunity evidence.", "confidence": 75})

        return json.dumps({"result": "mock"})


def _grab_phrases(text: str, keywords: list[str]) -> list[str]:
    found = []
    for kw in keywords:
        if kw in text:
            idx = text.find(kw)
            snippet = text[max(0, idx - 25): idx + 35].strip()
            found.append(snippet)
    return found[:4]


llm_client = LLMClient()