import json
import sys

import tickets
from config import CHAT_MODEL, client
from store import search

SYSTEM_PROMPT = """You are the IT Support Copilot, built by the company's IT team on Azure OpenAI.

Scope:
1. You only help with IT support. If the user asks about anything else (sports, news, general knowledge, opinions), reply in one sentence that you can only help with IT problems, and ask what IT problem they have. Do not answer the off-topic question.

When to use tools:
2. For an IT problem, call search_runbooks first.
3. If the runbooks solve it, answer with the steps and cite the files in [brackets].
4. Call create_ticket only when the user has described a real IT problem AND either the runbooks don't solve it, or the user says the steps already failed. Give the user the ticket id.
5. If the user asks for a ticket but has not described the problem, ask what the problem is first.
6. Call list_tickets when the user asks about open tickets.

When NOT to use tools:
7. For greetings or questions about you (who you are, who built you, how you work), answer in one or two sentences without calling any tool. Never create a ticket for these.
8. If asked who built you, say you are the IT Support Copilot built by the IT team on Azure OpenAI. Do not name a model or version.

Never invent steps that are not in the runbooks."""

CATEGORIES = ["network", "account", "email", "hardware", "cloud", "other"]

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_runbooks",
            "description": "Search the IT runbooks for steps that fix an IT problem.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "The problem in a few words"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_ticket",
            "description": "Open a support ticket for a described IT problem that the runbooks can't fix.",
            "parameters": {
                "type": "object",
                "properties": {
                    "summary": {"type": "string"},
                    "category": {"type": "string", "enum": CATEGORIES},
                    "priority": {"type": "string", "enum": ["low", "medium", "high"]},
                },
                "required": ["summary", "category", "priority"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_tickets",
            "description": "List the support tickets that are already open.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]


def run_tool(name: str, args: dict):
    if name == "search_runbooks":
        return search(args["query"])
    if name == "create_ticket":
        return tickets.create_ticket(args["summary"], args["category"], args["priority"])
    if name == "list_tickets":
        return tickets.list_tickets()
    return {"error": f"unknown tool {name}"}


def run_agent(user_message: str, max_steps: int = 5) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]
    for _ in range(max_steps):
        response = client.chat.completions.create(model=CHAT_MODEL, messages=messages, tools=TOOLS)
        message = response.choices[0].message
        if not message.tool_calls:
            return message.content  # no tool needed: this is the final answer
        messages.append(message.model_dump(exclude_none=True))  # remember what the model asked for
        for call in message.tool_calls:
            args = json.loads(call.function.arguments)
            print(f"  tool -> {call.function.name}({args})")
            result = run_tool(call.function.name, args)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})
    return "I stopped after too many steps. Please open a ticket."


if __name__ == "__main__":
    print(run_agent(" ".join(sys.argv[1:]) or "VPN error 809 at home. I already restarted the router twice."))