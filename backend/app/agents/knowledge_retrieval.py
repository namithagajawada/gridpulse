"""Retrieves the organizational knowledge most relevant to the current
situation (playbooks, SOPs, product docs, best practices)."""
from .base import Agent
from app.knowledge_base import knowledge_base


class KnowledgeRetrievalAgent(Agent):
    name = "KnowledgeRetrievalAgent"

    async def run(self, state: dict) -> dict:
        analysis = state.get("interaction_analysis", {})
        query_terms = " ".join(
            analysis.get("key_issues", []) + analysis.get("business_intent", [])
        ) or state["interaction_text"][:200]
        docs = knowledge_base.search(query_terms, top_k=3)
        state["knowledge_context"] = docs
        return state
