#!/usr/bin/env python3
"""Genuinely blind cross-family prediction pass for arXiv:2609.35738v1.

Calls two models via raw OpenRouter API (no filesystem tie to this session,
no repository context, no prior exposure to this reading) with only the
paper's title, author block, and abstract -- verbatim from the PDF text
layer, nothing added. The paper's own printed text gives no institutional
affiliation anywhere near the author names (only equal-contribution/
project-lead/equal-advising footnote markers); the affiliations named in
this reading's Disclosure section come from the Acknowledgment section
further into the paper, which is NOT included in the front matter below.
So, unlike this series' sim_crsi_harness_memory/ blind pass (which did
include a numbered institution list), these two models have no
institutional prior to draw on at all.

This reading's own reader (an AI model) fetched this paper's full text
directly earlier in the same broader research session, before this specific
reading was staged, so a self-authored "blind" predictions file would not be
genuinely blind (the same reason sim_crsi_harness_memory/ had to disclose a
non-blind-prediction gap). This script is the reading's primary prediction
mechanism instead, run in place of, not in addition to, a self-authored
blind-predictions file.

Scoring against the primary source is done separately, by hand, against the
already-verified full-text extraction -- not by asking either model to
self-report whether its own predictions were correct.
"""
import json
import urllib.request

URL = "https://openrouter.ai/api/v1/chat/completions"
MODELS = [
    "deepseek/deepseek-v3.2",
    "meta-llama/llama-4-maverick",
]

# Verbatim from pdftotext -raw on the arXiv PDF (sha256
# 469fdb0f1673ab1aacce96d24a8a1f6a0c35a479db799e4574e65a3beb38678f): title,
# author block (with its footnote markers, defined below as printed at the
# foot of page 1), and the complete abstract. Nothing past the abstract is
# included -- no introduction, no related work, no results.
PAPER_FRONT_MATTER = """Harness Learning Enables
Generalizable Test-Time Adaptation

Alvin Zhang*+, Xuecheng Liu*, Zixuan Wang*
Fahim Tajwar, Daman Arora, Ruslan Salakhutdinov
Daniel Khashabi, Yuda Song^, Andrea Zanette^

(* Equal contribution. + Project lead. ^ Equal advising. No institutional
affiliation is printed near the author names in this paper's own text.)

Abstract

A language-model agent is jointly defined by its model and its harness, the
executable program that organizes model calls, tool use, and information
flow. Because different tasks call for different ways of organizing these
operations, the harness needs to be adapted using feedback from the task at
hand. We introduce harness learning, which trains a proposer model to
revise a solver's harness using execution feedback. We formulate this
process as meta-learning over executable programs, with harness revisions
playing the role of weight updates in gradient-based adaptation. We train
the proposer with reinforcement learning, using the task performance of
revised harnesses as the reward. At test time, the proposer uses feedback
from successive executions on a new task to refine the harness, without
performing any parameter-space update. Experiments on reasoning and
multi-hop question answering show that harness learning improves revision
quality and that the ability to adapt at test time transfers to unseen
tasks. Policies trained on individual revisions can continue improving
harnesses over multiple rounds, while the benefits of training on revision
sequences vary across settings. These findings suggest a path towards
continually learning agents that turn accumulated experience into
generalizable improvements."""

PROMPT = f"""You are acting as a peer reviewer making predictions before reading a paper in full. Below is the complete title, author block, and abstract of a machine learning paper. You are given nothing else -- no methodology, no results tables, no appendix, no other section text, and no institutional affiliation (the paper's own text does not print one near the author names).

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
