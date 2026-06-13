# Stem Agent

Test task submission for the JetBrains AI Engineering internship.

A minimal "stem agent" that doesn't start specialized. You give it a task class (Deep Research, Code Review, Security Audit, etc.), and it figures out how that kind of task is usually solved, writes its own specialized system prompt, runs the task, evaluates itself, and refines once if the result isn't good enough.

The idea comes directly from the task description: a stem cell reads its environment and decides what to become. Same concept, but for an AI agent.

## How it works

Five phases:

1. **Observe** — the agent learns how the given task class is typically approached
2. **Self-configure** — it writes its own specialized system prompt based on what it learned
3. **Execute** — it runs the actual task using that self-generated prompt
4. **Evaluate** — a separate LLM call scores the result 1–10
5. **Iterate** — if the score is below 7, the agent refines its own prompt and tries once more

The baseline for comparison is a raw LLM call with no phases and no self-configuration.

## Setup

```bash
pip install groq
export GROQ_API_KEY="your-key-here"
python3 stem_agent.py
```

The script uses Groq with Llama 3.3 70B because it's free and fast. Swapping to OpenAI is a 2-line change in the `ask()` function.

## What's tested

Three task classes, run side-by-side against the baseline:

- **Deep Research** : summarizing approaches to LLM hallucination
- **Code Review** : finding issues in a Python function
- **Security Audit** : auditing a vulnerable login endpoint

## Results

The stem agent generates genuinely different strategies and prompts for each task class: research-style for one, code-quality-style for another, vulnerability-prioritization for the third. That part of the concept works.

The scores from the LLM-as-judge evaluator clustered around 9/10 for both baseline and stem agent. That's actually a real and known limitation: LLMs are too generous when scoring outputs from the same model family. The metric isn't sensitive enough to detect smaller-scale improvements. In one case (Security Audit) the stem agent scored slightly lower than baseline, which I'd treat as noise rather than a real regression.

## Limitations and what I'd do with more time

Honest list of what's weak:

- Self-configuration only generates a prompt. It doesn't pick different tools, memory strategies, or architectures depending on the task. A stronger version would actually swap components, not just text.
- LLM-as-judge isn't reliable enough to drive the "stop evolving" decision. With more time I'd add an external check: fact-grounded eval for research tasks, real test execution for code tasks, vulnerability scanner output for security tasks.
- Only one refinement loop. A real stem cell-style system would loop until convergence with proper safeguards against drift.
- Three task classes is enough to show the concept but not enough to claim generalization.

## Files

- `stem_agent.py` : the main script
- `output.txt` : last run's comparison output