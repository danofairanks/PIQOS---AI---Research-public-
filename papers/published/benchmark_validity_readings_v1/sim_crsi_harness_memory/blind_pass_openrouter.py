#!/usr/bin/env python3
"""Genuinely blind cross-family prediction pass for arXiv:2611.18856v2.

Calls two models via raw OpenRouter API (no filesystem tie to this
session, no repository context, no prior exposure to this reading) with
only the paper's title, author/affiliation block, and abstract+keywords
-- verbatim from the PDF text layer, nothing added. Each model generates
its own falsifiable predictions independently; this script does not hand
either model the existing predictions_fixed_2026-12-09.md list, to avoid
anchoring a second reader on the first reader's framing.

Scoring against the primary source is done separately, by hand, against
the already-verified full-text extraction -- not by asking either model
to self-report whether its own predictions were correct.
"""
import json
import urllib.request

URL = "https://openrouter.ai/api/v1/chat/completions"
MODELS = [
    "deepseek/deepseek-v3.2",
    "meta-llama/llama-4-maverick",
]

# Verbatim from pdftotext -raw on the arXiv PDF (sha256
# 92840bceb41248c74f1d868ecefa9c49df520f3abb5cc39b78d252898c79f682),
# lines 1-36 of the extracted text: title, author/affiliation/email
# block, abstract, and keywords. Nothing past the keywords line is
# included -- no methodology, no results tables, no section text.
PAPER_FRONT_MATTER = """Self-Improvement Memory Enables Continual
Recursive Self-Improvement

Xin Yu1,4,*, Fei Xia1, Jiaqi Pan1, Youbao Tang1, Chengzhi Liu1, Adams Yu2, Sicong Jiang2, Yanfei Chen3,
Lingzhou Xue4 and Ting Yu1
1Google Cloud AI
2Google DeepMind
3Google Cloud AI Research
4The Pennsylvania State University

Harness optimization is often studied with a fixed
policy model and benchmark. When either changes,
the optimizer must decide which parts of an
evolved harness to reuse or revise, but the harness
alone may not explain why earlier edits were made
or how they performed. In this work, we study Con-
tinual Recursive Self-Improvement (CRSI), a set-
ting for continuing existing harness-optimization
methods across compatible benchmarks or policy
models. We propose Self-Improvement Memory
(SIM) for the harness optimizer, rather than the
task-solving policy. SIM groups edits by recur-
ring harness problem and records their rationale,
predicted and observed outcomes, and evaluation
context. New attempts extend this history as op-
timization continues. In our experiments across
four domains, SIM achieves higher final scores
than harness-only and root-cause-only continua-
tion in cross-dataset and pairwise cross-model com-
parisons. Across ten independent source runs in
coding, paired continuations with SIM improve fi-
nal scores by an average of 2.36 points over harness-
only continuation (p = 0.003).

Keywords: Recursive self-improvement, agent harnesses, continual learning"""

PROMPT = f"""You are acting as a peer reviewer making predictions before reading a paper in full. Below is the complete title, author/affiliation block, and abstract (including keywords) of a machine learning paper. You are given nothing else -- no methodology, no results tables, no appendix, no other section text.

Based only on what is below, write 5 to 8 specific, falsifiable predictions about this paper's methodology, evaluation design, or likely limitations -- things that could turn out to be true or false once the full paper is read. State each prediction in one or two sentences and give a confidence from 0 to 1 in parentheses at the end of each one. Number them P1, P2, etc. Do not pad with vague predictions that can't be checked against the text once it is read. Stop after your predictions -- do not speculate beyond what is given below, and do not ask for the rest of the paper.

---
{PAPER_FRONT_MATTER}
---"""


def call(model, max_tokens=900):
    payload = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": PROMPT}],
    }
    req = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode(),
        headers={"Authorization": "Bearer dummy", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        return json.loads(resp.read().decode())


if __name__ == "__main__":
    all_results = {}
    for model in MODELS:
        print(f"=== {model} ===")
        resp = call(model)
        all_results[model] = resp
        if "error" in resp:
            print(f"ERROR: {resp['error']}")
            continue
        msg = resp["choices"][0]["message"]
        print(msg.get("content"))
        print()

    with open("blind_pass_openrouter_raw.json", "w") as f:
        json.dump(all_results, f, indent=2)
