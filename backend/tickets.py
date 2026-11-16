import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

TICKETS_FILE = Path("tickets.json")


def _load() -> list[dict]:
    if not TICKETS_FILE.exists():
        return []
    return json.loads(TICKETS_FILE.read_text(encoding="utf-8"))


def _save(tickets: list[dict]) -> None:
    TICKETS_FILE.write_text(json.dumps(tickets, indent=2), encoding="utf-8")


def create_ticket(summary: str, category: str, priority: str) -> dict:
    ticket = {
        "id": uuid.uuid4().hex[:8],
        "summary": summary,
        "category": category,
        "priority": priority,
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    _save(_load() + [ticket])
    return ticket


def list_tickets() -> list[dict]:
    return _load()


def delete_ticket(ticket_id: str) -> bool:
    tickets = _load()
    kept = [t for t in tickets if t["id"] != ticket_id]
    _save(kept)
    return len(kept) < len(tickets)