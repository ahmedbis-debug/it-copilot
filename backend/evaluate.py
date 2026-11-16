import json
from pathlib import Path

from rag import answer
from store import search

cases = json.loads(Path("eval_set.json").read_text(encoding="utf-8"))
found_count = answer_count = 0

for case in cases:
    sources = [hit["source"] for hit in search(case["question"])]
    found = case["source"] is None or case["source"] in sources
    reply = answer(case["question"])["answer"].lower()
    has_words = all(word.lower() in reply for word in case["must_include"])
    found_count += found
    answer_count += has_words
    print("PASS" if found and has_words else "FAIL", "|", case["question"])

print(f"Retrieval {found_count}/{len(cases)} | Answers {answer_count}/{len(cases)}")