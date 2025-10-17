# template.py
"""
Scaffold remaining files & folders for Prompt Optimization Toolkit.

This will create the following structure (if they don't already exist):
- api/__init__.py
- api/groq_client.py
- api/server.py
- eval/__init__.py
- eval/evaluator.py
- eval/metrics.py
- templates/prompt_templates.json
- samples/examples.json
- demo/demo_commands.sh
- runs/      (empty directory)
- app.py     (placeholder file for Streamlit UI)
If a file already exists it will NOT be overwritten.
Run: python template.py
"""
import os
from pathlib import Path
import stat
import json

ROOT = Path(".").resolve()

FILES = {
    "api/__init__.py": "# api package\n",
    "api/groq_client.py": "# Paste the Groq client implementation here.\n# Use the GroqClient code I provided earlier.\n",
    "api/server.py": "# Paste the FastAPI orchestration/server code here.\n# Use the server scaffold I provided earlier.\n",
    "eval/__init__.py": "# eval package\n",
    "eval/evaluator.py": "# Paste evaluator.py content here (simple_similarity, score_output, save_run)\n",
    "eval/metrics.py": "# Paste metrics.py content here (weighted_score, etc.)\n",
    "templates/prompt_templates.json": json.dumps({
        "summarization": [
            "Summarize the following text in 2-3 sentences.",
            "Provide a concise summary and list 3 key points."
        ],
        "qa": [
            "Answer the question based on the text below. If not present, say 'insufficient information'.",
            "Provide a short answer and one supporting sentence from the text."
        ],
        "code": [
            "Write a unit test for the following Python function.",
            "Refactor the following function to be more readable and efficient."
        ]
    }, indent=2),
    "samples/examples.json": json.dumps({
        "summarization": [
            {
                "id": "sum_1",
                "input": "The quick brown fox jumps over the lazy dog. This sentence is commonly used to test fonts and typing.",
                "gold": "A sentence used to test fonts and typing that contains all letters of the English alphabet."
            }
        ],
        "qa": [
            {
                "id": "qa_1",
                "input": "Ada Lovelace was an English mathematician and writer, chiefly known for her work on Charles Babbage's early mechanical general-purpose computer, the Analytical Engine.",
                "question": "Who worked on the Analytical Engine?",
                "gold": "Ada Lovelace and Charles Babbage"
            }
        ],
        "code": [
            {
                "id": "code_1",
                "input": "def add(a, b):\n    return a + b\n",
                "gold_test": "assert add(2,3) == 5"
            }
        ]
    }, indent=2),
    "demo/demo_commands.sh": "#!/bin/bash\n# Demo commands\nexport GROQ_MOCK=1\nstreamlit run app.py\n",
    "runs/.keep": "# Directory to store saved runs. Files created at runtime will appear here.\n",
    "app.py": "# Paste the Streamlit app.py code here (UI for Prompt Optimization Toolkit).\n",
}

def safe_write(path: Path, content: str):
    if path.exists():
        print(f"SKIP (exists): {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"CREATED: {path}")
    # make demo script executable
    if path.name == "demo_commands.sh":
        st = path.stat()
        path.chmod(st.st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

def main():
    print(f"Scaffolding files under {ROOT}")
    for rel, content in FILES.items():
        p = ROOT / rel
        safe_write(p, content)
    # ensure runs dir exists (and is gitignored)
    runs_dir = ROOT / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)
    print("\nDONE. Next steps:")
    print("1) Open the created files and paste the code I provided earlier into them.")
    print("   - api/groq_client.py  <-- paste GroqClient implementation")
    print("   - eval/evaluator.py   <-- paste evaluator code (simple_similarity, save_run)")
    print("   - eval/metrics.py     <-- paste weighted_score implementation")
    print("   - app.py              <-- paste Streamlit UI code")
    print("   - api/server.py       <-- optional, paste FastAPI server scaffold")
    print("2) Make demo script executable (if not already): chmod +x demo/demo_commands.sh")
    print("3) Run the app in mock mode for Sprint 0:")
    print("   export GROQ_MOCK=1")
    print("   streamlit run app.py")
    print("\nIf you want, I can now paste the exact file contents into these files for you — tell me which file you'd like completed first.")
    
if __name__ == "__main__":
    main()
