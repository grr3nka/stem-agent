# Stem Agent v2 — Project Write-up

## What this is
A "stem agent": an agent that starts **blank** and whose only built-in capability
is an **evolution loop** — `observe → configure → execute → evaluate → evolve`.
Pointed at a task, it observes, figures out what tools and strategy it needs,
configures itself, and runs. Like a stem cell reading its environment and becoming
what's required.

This is a rebuild (v2) of a JetBrains AI-Engineering test task. I built a v1 for an
internship application, got detailed expert feedback explaining why it missed the
point, and this v2 directly addresses that feedback.

## The gap in v1 (the feedback, decoded)
- v1 was a **pre-specialized** agent with a learning loop — a research agent that
  got better at research. They wanted a **genuinely blank** agent whose only
  built-in capability is evolution.
- v1 graded itself with an **LLM-as-judge**, which clustered around 9/10 for both
  baseline and "evolved." That metric proved nothing — it wasn't sensitive, and a
  model judging its own family is too generous.
- The real test was two things: (1) be genuinely **agentic** (multi-step: act, read
  the result, decide, retry), and (2) measure the **evolution itself** — capability
  *before* vs *after* figuring out the domain — against an **external** ground truth.

## What v2 does differently
- **One domain: code.** Chosen because real test execution gives an honest metric
  where a blank agent can genuinely score low.
- **Ground truth = pytest pass-rate.** No LLM grades anything. Generated code is run
  against a hidden test suite; the score is `tests passed / total`.
- **Genuinely agentic.** The agent writes code, runs the tests, reads the failures,
  fixes, and retries — multi-step, visible in the transcript.
- **Evolution beyond the prompt.** When it evolves, the agent *selects which tools*
  to use, sets its own step budget, and writes its own strategy — not just rewording
  a system prompt.
- **Autonomous.** It is not handed a configuration. It takes one blank attempt,
  reads its own failures, and writes its own `AgentConfig` (tools + steps + strategy),
  then executes with it.
- **Domain-agnostic core.** The `stem/` core knows nothing about code. Domains plug
  in through a single `Domain` seam (`tasks`, `start_session`, `evaluate`). The same
  core could be pointed at a different domain by writing a new plug-in.
- **Model-swappable.** A `make_client` factory runs the same agent on Anthropic
  (Haiku/Sonnet/Opus) or any OpenAI-compatible provider (Groq/OpenAI/DeepSeek).

## Results (small-scale, single-domain, but honest)
Measured on an underspecified task set (functions where the prompt is deliberately
vague and the hidden tests are the real contract). Pass-rate, blank vs evolved:

**Cross-model (manual evolved config, averaged over 3 runs):**

| model | blank | evolved | gap |
|---|---|---|---|
| groq llama-3.3-70b (weaker) | 52% | 81% | **+29%** |
| Claude Haiku 4.5 | 74% | 100% | **+26%** |
| Claude Sonnet 4.6 (stronger) | 85% | ~100% | **~+15%** |

The clearest finding: **the weaker the base model, the more evolution buys it.** A
strong model is near-ceiling on small tasks so the loop adds less; a weaker one
genuinely needs it.

**Autonomous (the agent configures itself, Haiku):** blank **74% → 100%** across the
set — matching the hand-tuned config, which means the agent's *own* choices were as
good as mine. It picked different step budgets per task (3–4), and wrote strategies
that named the exact failures it had seen.

## How I kept it honest
- **The grader never sees a model.** It writes the candidate to a temp dir and runs
  real pytest in a subprocess; the agent's code is the only input. No answers are
  injected anywhere.
- **Reproducibility.** LLM APIs aren't fully deterministic even at `temperature=0`
  (batching/hardware), so single runs are noisy. I set `temperature=0` and added
  `--repeats N` to average over runs and report the mean (with the per-run spread
  visible). I treat model-level averages and cross-model trends as the signal, not
  single-task digits.
- **Crash-resilience.** A rate limit or interrupt on one model skips it and keeps the
  others' results instead of losing the whole run.
- **Sandbox (minimum).** Generated code runs only in a subprocess, in a throwaway temp
  dir, under a timeout — never imported into the main process.

## Honest limitations / what's still shallow
I'd rather name these than have them found:
1. **No held-out test set.** The agent's `run_tests` uses the *same* tests it's graded
   on, so it could overfit to the visible tests. The fix is a dev/eval split (run on a
   visible set, grade on a hidden one). Designed, not yet built.
2. **The baseline gets no feedback; the evolved agent sees its failures.** So part of
   the gap is "the value of seeing test results," which is the point — but it means the
   comparison is *one-shot-no-feedback* vs *observe-and-iterate*, not a perfectly matched
   control.
3. **Tasks are small.** Strong models sit near the ceiling, so their gaps are modest;
   the dramatic gaps come from weaker models. Not yet a near-zero baseline for frontier
   models.
4. **One domain is wired.** The domain-agnostic claim is architectural — the strongest
   proof would be pointing the same core at a non-code domain.
5. **"Evolution" is a single self-configuration step**, not a multi-generation search —
   the word is used loosely.
6. **Very small models can't tool-call reliably** (groq-8b), so they're excluded from the
   agentic comparison.

## What's next
- A React Flow dashboard that replays the evolution from the JSON event log (phases and
  chosen tools as nodes, the score climbing).
- The dev/eval split for a leakage-proof metric.
- A second domain, to demonstrate the domain-agnostic core for real.
