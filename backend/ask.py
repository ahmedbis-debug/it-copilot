import sys

from config import CHAT_MODEL, client

question = " ".join(sys.argv[1:]) or "In one sentence, what does a VPN do?"

response = client.chat.completions.create(
    model=CHAT_MODEL,
    messages=[
               {"role": "system", "content": "You are a friendly IT support assistant. Answer in simple Arabic."},
        {"role": "user", "content": question},
    ],
)

print(response.choices[0].message.content)
usage = response.usage
print(f"--- tokens: {usage.prompt_tokens} in, {usage.completion_tokens} out")