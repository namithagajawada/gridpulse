"""Attaches supporting evidence + knowledge-base citations to every
recommendation so business users can trust *why* it was suggested."""
from .base import Agent


class ExplainabilityAgent(Agent):
    name = "ExplainabilityAgent"

    async def run(self, state: dict) -> dict:
        knowledge = state.get("knowledge_context", [])
        for rec in state.get("recommendations", []):
            citations = [
                {"title": k["title"], "category": k["category"], "relevance": k["relevance"]}
                for k in knowledge[:2]
            ]
            rec["explanation"] = {
                "reasoning": state.get("reasoning", {}).get("situation_summary", ""),
                "evidence": rec.get("evidence", []),
                "citations": citations,
            }
        return state

