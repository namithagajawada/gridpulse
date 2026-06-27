"""Combines interaction analysis + knowledge + account history into one
unified situational picture (the 'Context Understanding Engine')."""
from .base import Agent
from app.database import db, loads


class ContextEngine(Agent):
    name = "ContextEngine"

    async def run(self, state: dict) -> dict:
        account_id = state["account_id"]
        with db() as conn:
            account = conn.execute(
                "SELECT * FROM accounts WHERE id=?", (account_id,)
            ).fetchone()
            past = conn.execute(
                "SELECT analysis_json FROM interactions WHERE account_id=? ORDER BY created_at DESC LIMIT 5",
                (account_id,),
            ).fetchall()

        account_dict = dict(account) if account else {}
        history = [loads(r["analysis_json"]) for r in past if r["analysis_json"]]

        state["context"] = {
            "account": account_dict,
            "history_summary": history,
            "current_analysis": state.get("interaction_analysis", {}),
            "knowledge": state.get("knowledge_context", []),
        }
        return state
