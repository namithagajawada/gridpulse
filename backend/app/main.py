# from fastapi import FastAPI, HTTPException
# from fastapi.middleware.cors import CORSMiddleware

# from app.database import init_db, db, loads
# from app.seed_data import seed
# from app.knowledge_base import knowledge_base
# from app.models import InteractionIn, ReviewAction, OutcomeIn
# from app.orchestrator import process_interaction
# from app.agents.learning_agent import LearningAgent

# app = FastAPI(title="GridPulse — Agentic Next Best Action Platform")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# learning_agent = LearningAgent()


# @app.on_event("startup")
# def startup():
#     init_db()
#     seed()
#     knowledge_base.refresh()


# @app.get("/api/accounts")
# def list_accounts():
#     with db() as conn:
#         rows = conn.execute("SELECT * FROM accounts ORDER BY health_score ASC").fetchall()
#     return [dict(r) for r in rows]


# @app.get("/api/accounts/{account_id}")
# def get_account(account_id: str):
#     with db() as conn:
#         acc = conn.execute("SELECT * FROM accounts WHERE id=?", (account_id,)).fetchone()
#         interactions = conn.execute(
#             "SELECT * FROM interactions WHERE account_id=? ORDER BY created_at DESC", (account_id,)
#         ).fetchall()
#         recs = conn.execute(
#             "SELECT * FROM recommendations WHERE account_id=? ORDER BY created_at DESC", (account_id,)
#         ).fetchall()
#     if not acc:
#         raise HTTPException(404, "Account not found")
#     return {
#         "account": dict(acc),
#         "interactions": [dict(r) for r in interactions],
#         "recommendations": [dict(r) for r in recs],
#     }


# @app.post("/api/interactions")
# async def submit_interaction(payload: InteractionIn):
#     """Ingest a new customer interaction and run the full agentic pipeline:
#     analysis -> knowledge retrieval -> context -> risk/opportunity ->
#     reasoning -> recommendation -> explainability."""
#     result = await process_interaction(payload.account_id, payload.channel, payload.text)
#     return result


# @app.get("/api/recommendations")
# def list_recommendations(status: str | None = None):
#     with db() as conn:
#         if status:
#             rows = conn.execute(
#                 "SELECT * FROM recommendations WHERE status=? ORDER BY created_at DESC", (status,)
#             ).fetchall()
#         else:
#             rows = conn.execute("SELECT * FROM recommendations ORDER BY created_at DESC").fetchall()
#     out = []
#     for r in rows:
#         d = dict(r)
#         d["explanation"] = loads(d.pop("evidence_json"))
#         out.append(d)
#     return out


# @app.post("/api/recommendations/review")
# async def review_recommendation(payload: ReviewAction):
#     """Human-in-the-loop: approve / reject / modify / escalate a recommendation."""
#     status_map = {"approve": "approved", "reject": "rejected", "modify": "modified", "escalate": "escalated"}
#     if payload.action not in status_map:
#         raise HTTPException(400, "Invalid action")

#     with db() as conn:
#         row = conn.execute("SELECT * FROM recommendations WHERE id=?", (payload.recommendation_id,)).fetchone()
#         if not row:
#             raise HTTPException(404, "Recommendation not found")
#         new_action = payload.modified_action if payload.action == "modify" and payload.modified_action else row["action"]
#         conn.execute(
#             "UPDATE recommendations SET status=?, action=? WHERE id=?",
#             (status_map[payload.action], new_action, payload.recommendation_id),
#         )
#     return {"ok": True, "status": status_map[payload.action]}


# @app.post("/api/outcomes")
# async def submit_outcome(payload: OutcomeIn):
#     """Continuous learning: record whether an executed action worked, and
#     update the account's health score accordingly."""
#     await learning_agent.record_outcome(payload.recommendation_id, payload.result, payload.notes or "")

#     with db() as conn:
#         rec = conn.execute(
#             "SELECT account_id FROM recommendations WHERE id=?", (payload.recommendation_id,)
#         ).fetchone()
#         if rec:
#             delta = {"positive": 6, "neutral": 0, "negative": -8}.get(payload.result, 0)
#             conn.execute(
#                 "UPDATE accounts SET health_score = MIN(100, MAX(0, health_score + ?)) WHERE id=?",
#                 (delta, rec["account_id"]),
#             )
#     return {"ok": True}


# @app.get("/api/knowledge")
# def list_knowledge():
#     with db() as conn:
#         rows = conn.execute("SELECT * FROM knowledge_docs").fetchall()
#     return [dict(r) for r in rows]


# @app.get("/api/learning/success-rate")
# def success_rate(category: str):
#     return {"category": category, "success_rate": learning_agent.success_rate_for_category(category)}


# @app.get("/api/health")
# def health():
#     return {"status": "ok"}

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db, db, loads, new_id
from app.seed_data import seed
from app.knowledge_base import knowledge_base
from app.models import AccountIn, InteractionIn, ReviewAction, OutcomeIn
from app.orchestrator import process_interaction
from app.agents.learning_agent import LearningAgent

app = FastAPI(title="GridPulse — Agentic Next Best Action Platform")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

learning_agent = LearningAgent()


@app.on_event("startup")
def startup():
    init_db()
    seed()
    knowledge_base.refresh()


@app.get("/api/accounts")
def list_accounts():
    with db() as conn:
        rows = conn.execute("SELECT * FROM accounts ORDER BY health_score ASC").fetchall()
    return [dict(r) for r in rows]


@app.post("/api/accounts")
def create_account(payload: AccountIn):
    """Onboard a new client account. This is what makes the platform usable
    beyond the 3 demo accounts — any number of real clients can be added
    here without touching code or the seed data."""
    account_id = "acc_" + new_id()
    with db() as conn:
        conn.execute(
            "INSERT INTO accounts (id,name,industry,segment,arr,renewal_date,sites,health_score) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (account_id, payload.name, payload.industry, payload.segment, payload.arr,
             payload.renewal_date, payload.sites, payload.health_score),
        )
    return {"id": account_id, **payload.dict()}


@app.delete("/api/accounts/{account_id}")
def delete_account(account_id: str):
    """Remove a client account and everything tied to it (interactions,
    recommendations, outcomes, pipeline traces) — useful for cleaning up
    test/demo accounts."""
    with db() as conn:
        acc = conn.execute("SELECT id FROM accounts WHERE id=?", (account_id,)).fetchone()
        if not acc:
            raise HTTPException(404, "Account not found")
        rec_ids = [r["id"] for r in conn.execute(
            "SELECT id FROM recommendations WHERE account_id=?", (account_id,)
        ).fetchall()]
        for rid in rec_ids:
            conn.execute("DELETE FROM outcomes WHERE recommendation_id=?", (rid,))
        conn.execute("DELETE FROM recommendations WHERE account_id=?", (account_id,))
        conn.execute("DELETE FROM pipeline_runs WHERE account_id=?", (account_id,))
        conn.execute("DELETE FROM interactions WHERE account_id=?", (account_id,))
        conn.execute("DELETE FROM accounts WHERE id=?", (account_id,))
    return {"ok": True}


@app.get("/api/accounts/{account_id}")
def get_account(account_id: str):
    with db() as conn:
        acc = conn.execute("SELECT * FROM accounts WHERE id=?", (account_id,)).fetchone()
        interactions = conn.execute(
            "SELECT * FROM interactions WHERE account_id=? ORDER BY created_at DESC", (account_id,)
        ).fetchall()
        recs = conn.execute(
            "SELECT * FROM recommendations WHERE account_id=? ORDER BY created_at DESC", (account_id,)
        ).fetchall()
    if not acc:
        raise HTTPException(404, "Account not found")
    return {
        "account": dict(acc),
        "interactions": [dict(r) for r in interactions],
        "recommendations": [dict(r) for r in recs],
    }


@app.post("/api/interactions")
async def submit_interaction(payload: InteractionIn):
    """Ingest a new customer interaction and run the full agentic pipeline:
    analysis -> knowledge retrieval -> context -> risk/opportunity ->
    reasoning -> recommendation -> explainability."""
    result = await process_interaction(payload.account_id, payload.channel, payload.text)
    return result


@app.get("/api/recommendations")
def list_recommendations(status: str | None = None):
    with db() as conn:
        if status:
            rows = conn.execute(
                "SELECT * FROM recommendations WHERE status=? ORDER BY created_at DESC", (status,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM recommendations ORDER BY created_at DESC").fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["explanation"] = loads(d.pop("evidence_json"))
        out.append(d)
    return out


@app.post("/api/recommendations/review")
async def review_recommendation(payload: ReviewAction):
    """Human-in-the-loop: approve / reject / modify / escalate a recommendation."""
    status_map = {"approve": "approved", "reject": "rejected", "modify": "modified", "escalate": "escalated"}
    if payload.action not in status_map:
        raise HTTPException(400, "Invalid action")

    with db() as conn:
        row = conn.execute("SELECT * FROM recommendations WHERE id=?", (payload.recommendation_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Recommendation not found")
        new_action = payload.modified_action if payload.action == "modify" and payload.modified_action else row["action"]
        conn.execute(
            "UPDATE recommendations SET status=?, action=? WHERE id=?",
            (status_map[payload.action], new_action, payload.recommendation_id),
        )
    return {"ok": True, "status": status_map[payload.action]}


@app.post("/api/outcomes")
async def submit_outcome(payload: OutcomeIn):
    """Continuous learning: record whether an executed action worked, and
    update the account's health score accordingly."""
    await learning_agent.record_outcome(payload.recommendation_id, payload.result, payload.notes or "")

    with db() as conn:
        rec = conn.execute(
            "SELECT account_id FROM recommendations WHERE id=?", (payload.recommendation_id,)
        ).fetchone()
        if rec:
            delta = {"positive": 6, "neutral": 0, "negative": -8}.get(payload.result, 0)
            conn.execute(
                "UPDATE accounts SET health_score = MIN(100, MAX(0, health_score + ?)) WHERE id=?",
                (delta, rec["account_id"]),
            )
    return {"ok": True}


@app.get("/api/knowledge")
def list_knowledge():
    with db() as conn:
        rows = conn.execute("SELECT * FROM knowledge_docs").fetchall()
    return [dict(r) for r in rows]


@app.get("/api/learning/success-rate")
def success_rate(category: str):
    return {"category": category, "success_rate": learning_agent.success_rate_for_category(category)}


@app.get("/api/metrics")
def get_metrics():
    """Platform-level evaluation metrics: review throughput, approval rate,
    per-category success rate from the Learning Agent's outcome history, and
    an account health overview. Backs the dashboard's Metrics screen and is
    the 'measurable business outcomes' the brief asks for."""
    with db() as conn:
        accounts = [dict(r) for r in conn.execute(
            "SELECT id, name, health_score FROM accounts ORDER BY health_score ASC"
        ).fetchall()]
        total_interactions = conn.execute("SELECT COUNT(*) c FROM interactions").fetchone()["c"]
        recs = conn.execute("SELECT category, status FROM recommendations").fetchall()
        outcomes_count = conn.execute("SELECT COUNT(*) c FROM outcomes").fetchone()["c"]

    review_breakdown = {"pending": 0, "approved": 0, "rejected": 0, "modified": 0, "escalated": 0}
    categories = sorted({r["category"] for r in recs})
    for r in recs:
        review_breakdown[r["status"]] = review_breakdown.get(r["status"], 0) + 1

    reviewed = sum(v for k, v in review_breakdown.items() if k != "pending")
    approval_rate = round(review_breakdown["approved"] / reviewed, 3) if reviewed else None

    category_success = []
    for cat in categories:
        with db() as conn:
            cnt = conn.execute(
                """SELECT COUNT(*) c FROM outcomes o
                   JOIN recommendations r ON r.id = o.recommendation_id
                   WHERE r.category=?""",
                (cat,),
            ).fetchone()["c"]
        category_success.append({
            "category": cat,
            "success_rate": round(learning_agent.success_rate_for_category(cat), 3),
            "outcomes_recorded": cnt,
        })

    avg_health = round(sum(a["health_score"] for a in accounts) / len(accounts), 1) if accounts else 0

    return {
        "totals": {
            "accounts": len(accounts),
            "interactions": total_interactions,
            "recommendations": len(recs),
            "outcomes_recorded": outcomes_count,
        },
        "review_breakdown": review_breakdown,
        "approval_rate": approval_rate,
        "category_success": category_success,
        "accounts": accounts,
        "avg_health": avg_health,
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}