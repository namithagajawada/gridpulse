"""The Business Reasoning Engine: weighs risks vs opportunities vs business
objectives to decide what kind of action should dominate the recommendation
set (e.g. risk mitigation should usually outrank upsell)."""
from .base import Agent


class ReasoningAgent(Agent):
    name = "ReasoningAgent"
    system_prompt = (
        "You are the business reasoning layer of a decision platform. Given "
        "risks, opportunities and account context, summarize the situation "
        "and decide the priority axis. Respond ONLY with JSON: "
        '{"situation_summary":"...","priority_axis":"risk_first|growth_first|balanced"}'
    )

    async def run(self, state: dict) -> dict:
        prompt = (
            f"Risks: {state.get('risks')}\n"
            f"Opportunities: {state.get('opportunities')}\n"
            f"Account: {state['context'].get('account')}\n"
        )
        result = await self.ask_json(prompt)
        state["reasoning"] = result
        return state
