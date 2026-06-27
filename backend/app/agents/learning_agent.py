"""Stores outcomes of executed/approved recommendations so future Planner
runs can see what worked, closing the feedback loop ('Continuous Learning')."""
from .base import Agent
from app.database import db, new_id, now


class LearningAgent(Agent):
    name = "LearningAgent"

    async def record_outcome(self, recommendation_id: str, result: str, notes: str = ""):
        with db() as conn:
            conn.execute(
                "INSERT INTO outcomes (id, recommendation_id, result, notes, created_at) VALUES (?,?,?,?,?)",
                (new_id(), recommendation_id, result, notes, now()),
            )

    def success_rate_for_category(self, category: str) -> float:
        with db() as conn:
            rows = conn.execute(
                """SELECT o.result FROM outcomes o
                   JOIN recommendations r ON r.id = o.recommendation_id
                   WHERE r.category = ?""",
                (category,),
            ).fetchall()
        if not rows:
            return 0.5
        wins = sum(1 for r in rows if r["result"] == "positive")
        return wins / len(rows)

