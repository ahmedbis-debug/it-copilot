import os
import uuid
from datetime import datetime, timezone

from azure.cosmos import CosmosClient
from azure.cosmos.exceptions import CosmosResourceNotFoundError
from dotenv import load_dotenv

load_dotenv()
cosmos = CosmosClient(os.environ["COSMOS_ENDPOINT"], credential=os.environ["COSMOS_KEY"])
container = cosmos.get_database_client("copilot").get_container_client("tickets")


def create_ticket(summary: str, category: str, priority: str) -> dict:
    ticket = {
        "id": uuid.uuid4().hex[:8],
        "summary": summary,
        "category": category,
        "priority": priority,
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    container.upsert_item(ticket)
    return ticket


def list_tickets() -> list[dict]:
    query = "SELECT c.id, c.summary, c.category, c.priority, c.created FROM c ORDER BY c.created DESC"
    return list(container.query_items(query=query, enable_cross_partition_query=True))


def delete_ticket(ticket_id: str) -> bool:
    try:
        container.delete_item(item=ticket_id, partition_key=ticket_id)
        return True
    except CosmosResourceNotFoundError:
        return False