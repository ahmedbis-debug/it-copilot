import store
from docs import RUNBOOK_DIR, read_file

for path in sorted(RUNBOOK_DIR.iterdir()):
    if path.suffix.lower() in {".md", ".txt", ".pdf"}:
        count = store.add_document(path.name, read_file(path))
        print(f"{path.name}: {count} chunks")

print("In the store now:", store.list_documents())