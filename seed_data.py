"""
Seed script — populates CommArchive with realistic sample communication logs.
Run: python seed_data.py
"""
import asyncio
import httpx
from datetime import datetime, timedelta
import random

BASE_URL = "http://localhost:8000"

SAMPLE_LOGS = [
    {
        "channel": "email",
        "sender": "alice@corp.com",
        "recipient": "bob@corp.com",
        "subject": "Q3 Compliance Report",
        "body": "Hi Bob, please find attached the Q3 compliance report for review. All regulatory requirements have been met.",
        "timestamp": (datetime.utcnow() - timedelta(days=5)).isoformat(),
    },
    {
        "channel": "email",
        "sender": "compliance@smarsh.com",
        "recipient": "team@corp.com",
        "subject": "Policy Update: Communication Archiving",
        "body": "Effective immediately, all electronic communications must be archived per the updated retention policy.",
        "timestamp": (datetime.utcnow() - timedelta(days=3)).isoformat(),
    },
    {
        "channel": "chat",
        "sender": "john.doe",
        "recipient": "jane.smith",
        "subject": None,
        "body": "Hey, did you review the contract terms? We need sign-off before end of day.",
        "timestamp": (datetime.utcnow() - timedelta(hours=10)).isoformat(),
    },
    {
        "channel": "sms",
        "sender": "+1-555-0101",
        "recipient": "+1-555-0202",
        "subject": None,
        "body": "Meeting rescheduled to 3pm. Please confirm.",
        "timestamp": (datetime.utcnow() - timedelta(hours=6)).isoformat(),
    },
    {
        "channel": "chat",
        "sender": "risk.team",
        "recipient": "legal.team",
        "subject": None,
        "body": "The risk assessment for the merger has been flagged. Immediate legal review needed.",
        "timestamp": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
    },
    {
        "channel": "email",
        "sender": "hr@corp.com",
        "recipient": "all-staff@corp.com",
        "subject": "Annual Review Reminders",
        "body": "Please complete your annual compliance training by Friday. Non-completion will be escalated.",
        "timestamp": (datetime.utcnow() - timedelta(days=1)).isoformat(),
    },
    {
        "channel": "social",
        "sender": "trader_jane",
        "recipient": "public",
        "subject": None,
        "body": "Excited about new product launch next week! #innovation",
        "timestamp": (datetime.utcnow() - timedelta(hours=1)).isoformat(),
    },
    {
        "channel": "voice",
        "sender": "+1-555-0303",
        "recipient": "+1-555-0404",
        "subject": "Call transcript: Broker discussion",
        "body": "Transcript: Discussion about portfolio rebalancing and regulatory compliance requirements for Q4.",
        "timestamp": datetime.utcnow().isoformat(),
    },
]

async def seed():
    async with httpx.AsyncClient() as client:
        # Health check
        r = await client.get(f"{BASE_URL}/health")
        print(f"Health: {r.json()}")

        print(f"\nSeeding {len(SAMPLE_LOGS)} logs...\n")
        for log in SAMPLE_LOGS:
            r = await client.post(f"{BASE_URL}/logs/", json=log)
            if r.status_code == 201:
                data = r.json()
                print(f"✅ [{log['channel'].upper()}] {log['sender']} → {log['recipient']} | indexed={data.get('indexed')}")
            else:
                print(f"❌ Failed: {r.text}")

        print("\n✅ Seeding complete!")
        print(f"\nTry searching: GET {BASE_URL}/search/?q=compliance")

if __name__ == "__main__":
    asyncio.run(seed())
