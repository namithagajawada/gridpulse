
"""Base class every specialized agent inherits from."""
import json
from app.llm import llm_client


class Agent:
    name: str = "BaseAgent"
    system_prompt: str = "You are a helpful business analyst."

    async def ask_json(self, user_prompt: str) -> dict:
        raw = await llm_client.complete(self.system_prompt, user_prompt, json_mode=True)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            start, end = raw.find("{"), raw.rfind("}")
            if start != -1 and end != -1:
                try:
                    return json.loads(raw[start:end + 1])
                except Exception:
                    pass
            return {}

    async def run(self, state: dict) -> dict:
        raise NotImplementedError

















