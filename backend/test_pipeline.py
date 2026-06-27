import asyncio

from app.database import init_db
from app.agents.seed_data import seed
from app.agents.orchestrator import process_interaction

init_db()
seed()

async def main():
    res = await process_interaction(
        "acc_meridian",
        "meeting_transcript",
        "We are experiencing integration issues with the dashboard. Support has been slow, third time raising this. Also evaluating another vendor for our second site. Renewal is next month."
    )

    print("REASONING:", res["reasoning"])
    print("RECS:")

    for r in res["recommendations"]:
        print(
            "-",
            r["priority"],
            r["action"],
            r["confidence"],
            r["category"],
            "| explanation citations:",
            r.get("explanation", {}).get("citations")
        )

asyncio.run(main())