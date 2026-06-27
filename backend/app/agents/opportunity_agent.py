"""Detects upsell / cross-sell / expansion / retention opportunities."""
from .base import Agent


class OpportunityAgent(Agent):
    name = "OpportunityAgent"
    system_prompt = (
        "You are a B2B growth analyst for an energy/infrastructure services "
        "provider. Given account context, identify upsell, cross-sell, "
        "expansion or retention opportunities. Respond ONLY with JSON: "
        '{"opportunities":[{"type":"...","evidence":"...","estimated_impact":"Low|Medium|High"}]}'
    )

    async def run(self, state: dict) -> dict:
        result = await self.ask_json(
            f"Account context:\n{state['context']}\n\nIdentify growth opportunities."
        )
        state["opportunities"] = result.get("opportunities", [])
        return state
