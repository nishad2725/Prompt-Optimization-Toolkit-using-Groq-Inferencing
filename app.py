# Paste the Streamlit app.py code here (UI for Prompt Optimization Toolkit).
"""
Streamlit UI for the Prompt Optimization Toolkit (MVP).
Features:
- Choose task (summarization/qa/code)
- Pick sample input
- Generate n prompt variants (templated)
- Call GroqClient (mock or live)
- Show outputs and basic metrics, save run
"""
import os
import json
import streamlit as st
from api.groq_client import GroqClient
from eval.evaluator import score_output, save_run
from eval.metrics import weighted_score

BASE_DIR = os.path.dirname(__file__)

def load_json(p):
    with open(os.path.join(BASE_DIR, p), "r") as f:
        return json.load(f)

TEMPLATES = load_json("templates/prompt_templates.json")
SAMPLES = load_json("samples/examples.json")

st.set_page_config(page_title="Prompt Optimization Toolkit", layout="wide")

st.title("Prompt Optimization Toolkit (Groq-first MVP)")

task = st.selectbox("Task", options=["summarization", "qa", "code"])
samples = SAMPLES.get(task, [])
sample_options = {s["id"]: s for s in samples}
sample_id = st.selectbox("Sample Input", options=list(sample_options.keys()))
sample = sample_options[sample_id]

n_variants = st.slider("Number of prompt variants", min_value=1, max_value=10, value=5)
model_name = st.text_input("Model name (Groq)", value="groq-1")
max_tokens = st.number_input("Max tokens", min_value=32, max_value=2048, value=256)

client = GroqClient()

st.markdown("### Prompt template")
base_template = st.selectbox("Choose base template", options=TEMPLATES.get(task, []))
extra_instructions = st.text_area("Extra instructions (optional)", value="Be concise.")

if st.button("Generate variants"):
    # create variants (simple templating + suffixes)
    variants = []
    suffixes = ["Be concise.", "Include an example.", "Write step-by-step.", "Be brief.", "Add edge cases."]
    for i in range(n_variants):
        suffix = suffixes[i % len(suffixes)]
        prompt = f"{base_template}\n\n{sample.get('input')}\n\n{extra_instructions}\n\n{suffix}"
        variants.append({"id": f"v{i+1}", "prompt": prompt})

    results = []
    for v in variants:
        resp = client.complete(v["prompt"], model=model_name, max_tokens=int(max_tokens))
        # reference selection depends on task
        ref = sample.get("gold") or sample.get("gold_test") or sample.get("question", "")
        scored = score_output(resp["text"], ref)
        scored["latency_ms"] = resp.get("latency_ms", 0)
        scored["variant_id"] = v["id"]
        scored["prompt"] = v["prompt"]
        scored["model"] = model_name
        scored["weighted_score"] = weighted_score(scored["similarity"], scored["latency_ms"])
        results.append(scored)

    st.success("Completed runs")
    # show table
    for r in results:
        st.write("#### Variant:", r["variant_id"])
        st.code(r["prompt"], language="text")
        col1, col2 = st.columns([3,1])
        with col1:
            st.markdown("**Output**")
            st.write(r["output"])
        with col2:
            st.markdown("**Metrics**")
            st.write({
                "similarity": round(r["similarity"], 3),
                "length": r["length"],
                "latency_ms": r["latency_ms"],
                "weighted_score": round(r["weighted_score"], 3)
            })
    if st.button("Save run"):
        run = {"task": task, "sample_id": sample_id, "model": model_name, "results": results}
        path = save_run(run)
        st.success(f"Saved run to {path}")
