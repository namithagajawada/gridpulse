"""Extracts sentiment, urgency, issues, requests and intent from a raw
customer interaction (transcript / email / CRM note)."""
from .base import Agent


class InteractionAnalysisAgent(Agent):
    name = "InteractionAnalysisAgent"
    system_prompt = (
        "You analyze a customer interaction transcript and extract structured "
        "sentiment, urgency, key issues, requests and business intent. "
        "Respond ONLY with strict JSON: "
        '{"sentiment":"positive|neutral|negative","urgency":"low|medium|high",'
        '"key_issues":[...],"requests":[...],"business_intent":[...]}'
    )

    async def run(self, state: dict) -> dict:
        text = state["interaction_text"]
        result = await self.ask_json(f"Interaction transcript:\n{text}")
        state["interaction_analysis"] = result
        return state
