"""
Seed data for GridPulse — domain: B2B Commercial Energy & Infrastructure
Services (a company that installs/operates solar, battery storage and
energy-management systems for commercial clients, billed as Energy-as-a-
Service / managed contracts).

Why this domain: it's a fresher "next best action" setting than the usual
SaaS-churn demo. Risk shows up as physical (outages, SLA breaches), revenue
shows up as multi-year contracts and metered usage, and growth shows up as
literal new sites/locations — concrete, visual, easy to narrate in a 5-minute
demo.
"""
from app.database import db, new_id, now

ACCOUNTS = [
    dict(id="acc_meridian", name="Meridian Logistics Park", industry="Logistics & Warehousing",
         segment="Enterprise", arr=480000, renewal_date="2026-08-15", sites=3, health_score=58),
    dict(id="acc_brightfoods", name="BrightFoods Cold Storage", industry="Food & Beverage",
         segment="Mid-Market", arr=210000, renewal_date="2026-11-02", sites=1, health_score=82),
    dict(id="acc_atlas", name="Atlas Manufacturing Group", industry="Manufacturing",
         segment="Enterprise", arr=650000, renewal_date="2026-07-20", sites=4, health_score=64),
]

KNOWLEDGE_DOCS = [
    dict(id="kb_churn_playbook", title="Churn Mitigation Playbook", category="Playbook", content=(
        "When an account shows negative sentiment combined with mention of a competitor or "
        "contract cancellation, escalate to an executive account review within 5 business days. "
        "Offer a service credit only after root cause of the technical issue is confirmed resolved. "
        "Do not propose new products to an at-risk account until the open issue is closed."
    )),
    dict(id="kb_escalation_sop", title="Technical Escalation SOP", category="SOP", content=(
        "Outages or repeated unresolved support tickets on energy monitoring or inverter systems "
        "must be assigned to a Senior Technical Specialist within 24 hours. Multiple support "
        "requests on the same site within 30 days automatically raises severity to High."
    )),
    dict(id="kb_expansion_guide", title="Multi-Site Expansion Guide", category="Best Practice", content=(
        "Accounts mentioning growth, new facilities, or additional sites are strong candidates for "
        "a multi-site rollout proposal. Lead with case studies from the same industry vertical and "
        "involve the original site's project engineer in the proposal call."
    )),
    dict(id="kb_storage_battery", title="Battery Storage Cross-Sell Guide", category="Product", content=(
        "Customers on demand-heavy tariffs (cold storage, manufacturing with shift work) benefit most "
        "from battery storage add-ons, which reduce peak demand charges by 15-30%. Best pitched during "
        "a quarterly business review, not during an active support issue."
    )),
    dict(id="kb_renewal_guidelines", title="Renewal Risk Guidelines", category="Policy", content=(
        "Any account with renewal date within 60 days AND an open high-severity ticket OR negative "
        "sentiment in the last interaction must be flagged for proactive renewal risk review before "
        "any upsell motion is initiated."
    )),
    dict(id="kb_predictive_maintenance", title="Predictive Maintenance Add-on Guide", category="Product", content=(
        "Predictive maintenance subscriptions fit accounts with repeated minor equipment issues that "
        "have not yet caused an outage. Frame it as preventing future downtime, citing the account's "
        "own ticket history as evidence."
    )),
]

SAMPLE_INTERACTIONS = [
    dict(account_id="acc_meridian", channel="meeting_transcript", text=(
        "We are experiencing integration issues with the new energy monitoring dashboard. "
        "Support response has been slow, this is the third time we've raised it. We are also "
        "evaluating another vendor for our second site. Our renewal is next month and honestly "
        "we are not feeling confident about it right now."
    )),
    dict(account_id="acc_brightfoods", channel="email", text=(
        "Quick update — the cold storage system has been running great since the last service "
        "visit. We're actually planning to open a second facility in Q3 and would love to talk "
        "about what an expansion would look like with your team."
    )),
    dict(account_id="acc_atlas", channel="support_ticket", text=(
        "Inverter on Line 2 tripped again this morning, second time this month. Production was "
        "down for almost an hour. We need this looked at urgently before it happens during a "
        "bigger production run."
    )),
]


def seed():
    with db() as conn:
        existing = conn.execute("SELECT COUNT(*) c FROM accounts").fetchone()["c"]
        if existing:
            return  # already seeded

        for a in ACCOUNTS:
            conn.execute(
                "INSERT INTO accounts (id,name,industry,segment,arr,renewal_date,sites,health_score) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (a["id"], a["name"], a["industry"], a["segment"], a["arr"], a["renewal_date"],
                 a["sites"], a["health_score"]),
            )

        for k in KNOWLEDGE_DOCS:
            conn.execute(
                "INSERT INTO knowledge_docs (id,title,category,content) VALUES (?,?,?,?)",
                (k["id"], k["title"], k["category"], k["content"]),
            )

        for i in SAMPLE_INTERACTIONS:
            conn.execute(
                "INSERT INTO interactions (id,account_id,channel,raw_text,analysis_json,created_at) "
                "VALUES (?,?,?,?,?,?)",
                (new_id(), i["account_id"], i["channel"], i["text"], None, now()),
            )