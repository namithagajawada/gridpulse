
"""
Wraps the Planner's pipeline run with persistence: stores the interaction,
the full pipeline trace, and every generated recommendation into the shared
SQLite memory store, so the dashboard and the Learning Agent can use them.
"""
from app.agents.planner import PlannerAgent
from app.database import db, new_id, now, dumps

planner = PlannerAgent()


async def process_interaction(account_id: str, channel: str, text: str) -> dict:
    interaction_id = new_id()
    trace: list = []

    initial_state = {"account_id": account_id, "interaction_text": text}
    final_state = await planner.run_pipeline(initial_state, trace)

    run_id = new_id()
    with db() as conn:
        conn.execute(
            "INSERT INTO interactions (id, account_id, channel, raw_text, analysis_json, created_at) "
            "VALUES (?,?,?,?,?,?)",
            (interaction_id, account_id, channel, text,
             dumps(final_state.get("interaction_analysis")), now()),
        )
        conn.execute(
            "INSERT INTO pipeline_runs (id, account_id, trace_json, created_at) VALUES (?,?,?,?)",
            (run_id, account_id, dumps(trace), now()),
        )

        rec_ids = []
        for rec in final_state.get("recommendations", []):
            rec_id = new_id()
            rec_ids.append(rec_id)
            conn.execute(
                """INSERT INTO recommendations
                   (id, account_id, pipeline_run_id, action, category, priority, confidence,
                    expected_outcome, evidence_json, status, created_at)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                (rec_id, account_id, run_id, rec["action"], rec["category"], rec["priority"],
                 rec["confidence"], rec["expected_outcome"], dumps(rec.get("explanation", {})),
                 "pending", now()),
            )

    return {
        "interaction_id": interaction_id,
        "pipeline_run_id": run_id,
        "trace": trace,
        "context": final_state.get("context"),
        "risks": final_state.get("risks", []),
        "opportunities": final_state.get("opportunities", []),
        "reasoning": final_state.get("reasoning", {}),
        "recommendations": final_state.get("recommendations", []),
        "recommendation_ids": rec_ids,
    }