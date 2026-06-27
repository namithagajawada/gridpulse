"""
Planner Agent — the orchestration brain.

Rather than a hard-coded linear pipeline, the Planner inspects the evolving
state after each step and DECIDES which specialized agent should run next.
This is what makes GridPulse a reusable agentic platform rather than a fixed
script: adding a new agent means registering it here, not rewriting a chain.

For this hackathon build, the policy is a transparent rule table (fast,
deterministic, fully explainable, free) instead of asking an LLM to choose
the next step on every hop — but `decide_next` is the single seam you'd
replace with an LLM-driven planner call if you wanted dynamic, model-chosen
routing instead.
"""
from .interaction_analysis import InteractionAnalysisAgent
from .knowledge_retrieval import KnowledgeRetrievalAgent
from .context_engine import ContextEngine
from .risk_agent import RiskAgent
from .opportunity_agent import OpportunityAgent
from .reasoning_agent import ReasoningAgent
from .recommendation_agent import RecommendationAgent
from .explainability_agent import ExplainabilityAgent

AGENT_REGISTRY = {
    "interaction_analysis": InteractionAnalysisAgent(),
    "knowledge_retrieval": KnowledgeRetrievalAgent(),
    "context_engine": ContextEngine(),
    "risk": RiskAgent(),
    "opportunity": OpportunityAgent(),
    "reasoning": ReasoningAgent(),
    "recommendation": RecommendationAgent(),
    "explainability": ExplainabilityAgent(),
}


class PlannerAgent:
    name = "PlannerAgent"

    def decide_next(self, state: dict, completed: list[str]) -> str | None:
        """Returns the next agent key to run, or None when done."""
        order_with_guards = [
            ("interaction_analysis", lambda s: "interaction_text" in s),
            ("knowledge_retrieval", lambda s: "interaction_analysis" in s),
            ("context_engine", lambda s: "knowledge_context" in s),
            ("risk", lambda s: "context" in s),
            ("opportunity", lambda s: "context" in s),
            ("reasoning", lambda s: "risks" in s and "opportunities" in s),
            ("recommendation", lambda s: "reasoning" in s),
            ("explainability", lambda s: "recommendations" in s),
        ]
        for key, guard in order_with_guards:
            if key not in completed and guard(state):
                return key
        return None

    async def run_pipeline(self, initial_state: dict, trace: list) -> dict:
        state = dict(initial_state)
        completed: list[str] = []
        while True:
            next_key = self.decide_next(state, completed)
            if next_key is None:
                break
            agent = AGENT_REGISTRY[next_key]
            trace.append({"agent": agent.name, "status": "running"})
            state = await agent.run(state)
            completed.append(next_key)
            trace[-1]["status"] = "done"
        return state
