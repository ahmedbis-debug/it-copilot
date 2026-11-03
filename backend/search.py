import sys

from store import search

query = " ".join(sys.argv[1:]) or "VPN error 809"
for hit in search(query):
    print(f"[{hit['score']}] {hit['source']}: {hit['text'][:100]}...")