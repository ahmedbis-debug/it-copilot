from pathlib import Path

RUNBOOK_DIR = Path("runbooks")


def load_runbooks(folder: Path) -> dict[str, str]:
    """Read every .md file in the folder. Returns {file name: text}."""
    runbooks = {}
    for path in sorted(folder.glob("*.md")):
        runbooks[path.name] = path.read_text(encoding="utf-8")
    return runbooks


def find(runbooks: dict[str, str], word: str) -> None:
    """Print the files that contain the word, ignoring upper and lower case."""
    print(f"Searching for '{word}':")
    for name, text in runbooks.items():
        if word.lower() in text.lower():
            print(f"  - {name}")


def main() -> None:
    runbooks = load_runbooks(RUNBOOK_DIR)
    print(f"Found {len(runbooks)} runbooks")
    for name, text in runbooks.items():
        words = len(text.split())
        title = text.splitlines()[0] if text else "(empty)"
        print(f"- {name}: {words} words | {title}")

    find(runbooks, "VPN")
    find(runbooks, "can't connect")


if __name__ == "__main__":
    main()