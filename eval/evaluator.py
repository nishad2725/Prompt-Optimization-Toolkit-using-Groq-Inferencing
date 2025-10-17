# Paste evaluator.py content here (simple_similarity, score_output, save_run)
"""
Simple evaluator for prompt outputs.
Provides functions to compute basic metrics and save runs.
"""
import os, json, time
from difflib import SequenceMatcher

def simple_similarity(a: str, b: str) -> float:
    """Fallback similarity metric (0..1) using SequenceMatcher."""
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b).ratio()

def score_output(output: str, reference: str) -> dict:
    return {
        "output": output,
        "length": len(output),
        "similarity": simple_similarity(output, reference),
    }

def save_run(run_data: dict, out_dir="runs"):
    os.makedirs(out_dir, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")
    path = os.path.join(out_dir, f"run_{ts}.json")
    with open(path, "w") as f:
        json.dump(run_data, f, indent=2)
    return path
