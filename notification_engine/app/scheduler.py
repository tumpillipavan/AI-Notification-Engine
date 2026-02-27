import asyncio
from datetime import datetime, timedelta
from .models import db_instance
import random

async def reevaluate_deferred():
    while True:
        try:
            now = datetime.utcnow()
            for event in db_instance.deferred_events:
                if event["status"] == "pending" and event["retry_after"] <= now:
                    expires_at = event["expires_at"]
                    if expires_at and expires_at < now:
                        event["status"] = "expired"
                        continue

                    event["status"] = "sent"

                    db_instance.add_log(
                        user_id=event["user_id"],
                        event_type=event["event_type"],
                        message_hash=event.get("dedupe_key"),
                        decision="NOW",
                        reason="Processed from deferred queue",
                        rule_applied="scheduler_retry",
                        trace=["Retry timer expired", "Sent from scheduler"],
                        fallback=False,
                        latency=random.uniform(5, 15)
                    )

        except Exception as e:
            print(f"Scheduler error: {e}")

        await asyncio.sleep(10)
