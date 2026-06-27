"""Detects churn / revenue / escalation risk from the unified context."""
from .base import Agent


class RiskAgent(Agent):
    name = "RiskAgent"
    system_prompt = (
        "You are a B2B account risk analyst for an energy/infrastructure "
        "services provider. Given account context, identify churn risk, "
        "revenue risk and escalation risk. Respond ONLY with JSON: "
        '{"risks":[{"type":"...","severity":"low|medium|high","evidence":"..."}]}'
    )

    async def run(self, state: dict) -> dict:
        result = await self.ask_json(
            f"Account context:\n{state['context']}\n\nIdentify business risks."
        )
        state["risks"] = result.get("risks", [])
        return state
