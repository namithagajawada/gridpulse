# """Generates prioritized, ranked Next Best Actions from risks/opportunities,
# informed by the reasoning layer's priority axis and the organization's
# playbooks (knowledge_context)."""
# from .base import Agent

# PLAYBOOK = {
#     "Churn Risk": ("Schedule executive account review", "Customer Retention", 92),
#     "Escalation Risk": ("Assign senior technical specialist", "Customer Success", 90),
#     "Revenue Risk": ("Initiate contract health check call", "Customer Retention", 80),
#     "Expansion Opportunity": ("Propose multi-site rollout plan", "Revenue Growth", 78),
#     "Upsell Opportunity": ("Recommend predictive-maintenance add-on", "Revenue Growth", 74),
#     "Cross-Sell Opportunity": ("Introduce energy-storage bundle", "Revenue Growth", 70),
#     "Retention Opportunity": ("Schedule proactive success check-in", "Customer Success", 72),
# }


# class RecommendationAgent(Agent):
#     name = "RecommendationAgent"

#     async def run(self, state: dict) -> dict:
#         priority_axis = state.get("reasoning", {}).get("priority_axis", "balanced")
#         items = []

#         for r in state.get("risks", []):
#             action, category, base_conf = PLAYBOOK.get(
#                 r["type"], ("Escalate to account owner", "Customer Retention", 65)
#             )
#             conf = base_conf + (5 if r.get("severity") == "high" else 0)
#             items.append({
#                 "action": action,
#                 "category": category,
#                 "confidence": min(conf, 99),
#                 "expected_outcome": "Mitigate " + r["type"].lower(),
#                 "evidence": [r.get("evidence", "")],
#                 "source_type": "risk",
#                 "severity": r.get("severity", "medium"),
#             })

#         for o in state.get("opportunities", []):
#             action, category, base_conf = PLAYBOOK.get(
#                 o["type"], ("Explore account growth options", "Revenue Growth", 60)
#             )
#             impact = o.get("estimated_impact", "Medium")
#             conf = base_conf + (5 if impact == "High" else 0)
#             items.append({
#                 "action": action,
#                 "category": category,
#                 "confidence": min(conf, 99),
#                 "expected_outcome": f"Capture {o['type'].lower()} ({impact} impact)",
#                 "evidence": [o.get("evidence", "")],
#                 "source_type": "opportunity",
#                 "severity": "n/a",
#             })

#         # priority axis nudges ordering: risk-first pushes risk items up
#         def sort_key(item):
#             axis_bonus = 0
#             if priority_axis == "risk_first" and item["source_type"] == "risk":
#                 axis_bonus = 10
#             if priority_axis == "growth_first" and item["source_type"] == "opportunity":
#                 axis_bonus = 10
#             return -(item["confidence"] + axis_bonus)

#         items.sort(key=sort_key)
#         for i, item in enumerate(items, start=1):
#             item["priority"] = i

#         state["recommendations"] = items
#         return state

"""Generates prioritized, ranked Next Best Actions from risks/opportunities,
informed by the reasoning layer's priority axis and the organization's
playbooks (knowledge_context)."""
from .base import Agent

# Keyword-matched rather than exact-string-matched: a real LLM (Groq/Gemini)
# won't always return the identical casing/wording the mock does (e.g. it
# might say "churn risk" or "Customer churn risk" instead of "Churn Risk").
# Matching on a keyword substring keeps the playbook robust to that variance
# instead of silently falling through to the generic fallback action.
RISK_PLAYBOOK = [
    (["churn"], "Schedule executive account review", "Customer Retention", 92),
    (["escalat"], "Assign senior technical specialist", "Customer Success", 90),
    (["revenue", "payment", "contract"], "Initiate contract health check call", "Customer Retention", 80),
]
RISK_FALLBACK = ("Escalate to account owner", "Customer Retention", 65)

OPPORTUNITY_PLAYBOOK = [
    (["expansion", "expand", "growth", "new site", "scal"], "Propose multi-site rollout plan", "Revenue Growth", 78),
    (["upsell", "upgrade", "premium"], "Recommend predictive-maintenance add-on", "Revenue Growth", 74),
    (["cross-sell", "cross sell", "bundle", "complementary"], "Introduce energy-storage bundle", "Revenue Growth", 70),
    (["retention", "retain", "proactive"], "Schedule proactive success check-in", "Customer Success", 72),
]
OPPORTUNITY_FALLBACK = ("Explore account growth options", "Revenue Growth", 60)


def _match(playbook, fallback, type_text: str):
    t = (type_text or "").lower()
    for keywords, action, category, conf in playbook:
        if any(kw in t for kw in keywords):
            return action, category, conf
    return fallback


class RecommendationAgent(Agent):
    name = "RecommendationAgent"

    async def run(self, state: dict) -> dict:
        priority_axis = state.get("reasoning", {}).get("priority_axis", "balanced")
        items = []

        for r in state.get("risks", []):
            risk_type = r.get("type", "Risk")
            action, category, base_conf = _match(RISK_PLAYBOOK, RISK_FALLBACK, risk_type)
            conf = base_conf + (5 if r.get("severity") == "high" else 0)
            items.append({
                "action": action,
                "category": category,
                "confidence": min(conf, 99),
                "expected_outcome": "Mitigate " + risk_type.lower(),
                "evidence": [r.get("evidence", "")],
                "source_type": "risk",
                "severity": r.get("severity", "medium"),
            })

        for o in state.get("opportunities", []):
            opp_type = o.get("type", "Opportunity")
            action, category, base_conf = _match(OPPORTUNITY_PLAYBOOK, OPPORTUNITY_FALLBACK, opp_type)
            impact = o.get("estimated_impact", "Medium")
            conf = base_conf + (5 if "high" in str(impact).lower() else 0)
            items.append({
                "action": action,
                "category": category,
                "confidence": min(conf, 99),
                "expected_outcome": f"Capture {opp_type.lower()} ({impact} impact)",
                "evidence": [o.get("evidence", "")],
                "source_type": "opportunity",
                "severity": "n/a",
            })

        # priority axis nudges ordering: risk-first pushes risk items up
        def sort_key(item):
            axis_bonus = 0
            if priority_axis == "risk_first" and item["source_type"] == "risk":
                axis_bonus = 10
            if priority_axis == "growth_first" and item["source_type"] == "opportunity":
                axis_bonus = 10
            return -(item["confidence"] + axis_bonus)

        items.sort(key=sort_key)
        for i, item in enumerate(items, start=1):
            item["priority"] = i

        state["recommendations"] = items
        return state