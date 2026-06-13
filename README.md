# Stem Agent v2

An agent that starts **blank** and evolves into whatever a task class needs —
like a stem cell reading its environment and becoming what's required. Its only
built-in capability is the evolution loop itself:

```
observe -> configure -> execute -> evaluate -> evolve
```

This is a rebuild of [v1](v1/) after detailed expert feedback. The core change:
v1 was *pre-specialized* (a research agent that got better at research) and graded
its own output with an LLM, which clustered around 9/10 and proved nothing. v2 is a
genuinely blank agent measured against an **external ground truth** — pytest pass-rate
on real coding tasks — so the blank baseline honestly scores near zero before it evolves.
The delta between blank and evolved is the result.

## Status

🚧 In active build (6-day sprint). Day 1: skeleton + test harness.

## Structure

- `stem/` — the blank, domain-agnostic core. The evolution loop and the `Domain`
  seam live here. No code-specific logic.
- `domains/code/` — the code domain plugged into the core: coding tasks, their
  pytest graders, and the test runner.
- `v1/` — the original internship submission, kept for the before/after story.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your ANTHROPIC_API_KEY
```
