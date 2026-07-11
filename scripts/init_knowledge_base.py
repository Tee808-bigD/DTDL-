"""Initialize knowledge bases with sample data."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from rag_knowledge_base import get_knowledge_base

def init_knowledge_base(category):
    """Initialize a knowledge base category."""
    kb = get_knowledge_base(category)
    kb_path = Path(__file__).parent.parent / "knowledge_base" / category / "documents.json"

    if kb_path.exists():
        with open(kb_path, "r") as f:
            documents = json.load(f)
        kb.add_documents(documents)
        print(f"Initialized {category} KB with {len(documents)} docs")
    else:
        print(f"No docs for {category}")

def main():
    print("Initializing DTDL Knowledge Bases...")
    for category in ["billing", "technical", "retention"]:
        init_knowledge_base(category)
    print("Done!")

if __name__ == "__main__":
    main()
