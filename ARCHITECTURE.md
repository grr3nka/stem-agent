# Stem Agent v2 — Architecture & How It Works

A guide to what every part of this project is, how the agent goes from *blank* to
*evolved*, and where it could go next to become genuinely useful.

---

## 1. The whole thing, in plain words

Imagine a brand-new helper that's genuinely smart but starts with **no job**. It
doesn't know if it's a coder, a writer, or a detective — it's *blank*, like a stem
cell that hasn't decided what kind of cell to become. Its only built-in skill is the
ability to **figure out what it needs and reconfigure itself**.

We point it at a task — for example: *"write a small function that turns a number of
seconds into text like `1h 1m 1s`."* We keep the description a little **vague on
purpose**, exactly like a real-world job ticket that doesn't spell out every rule.

**Round 1 — the blank try.** We let it answer **once**, with **no tools and no second
chances**. It writes code from memory. Then we quietly run that code through a set of
hidden **checks** (tests). It passes most but trips on something it didn't think of
(like *"what if the input is invalid?"*). Score: **5 out of 6.**

**The clever bit.** The helper looks at *exactly which check it failed*. Then it
decides, **on its own**, how to get better: *"I should grab two tools — one to write
my code, one to run the checks — and keep going for a few rounds until everything
passes."* It writes that plan itself; we don't hand it over. This is the **evolve**
step — the stem cell choosing what to become.

**Round 2 — the evolved try.** Now it has the tools. It writes code → runs the checks
→ reads what failed → fixes it → runs again, looping until all checks pass. Score:
**6 out of 6.**

**The point:** the *same* helper went from 5/6 to 6/6 — not because we made it
smarter, but because it worked out **how to work** (which tools, what plan) by looking
at its own mistakes. And the score is honest because it's simply *"did the code
actually pass real checks when we ran it"* — no opinions, no guessing.

> The most interesting finding: a **weaker** model gains the most from this. A strong
> model nearly solves the task on the blank try, so evolving adds a little; a weaker one
> genuinely needs the loop. The gap *is* the value of evolution.

---

## 2. The repo, folder by folder

```
stem/          the blank CORE — knows nothing about code or any domain
domains/code/  the one world that's wired in: coding tasks + tools + grader
runs/          the agent's event logs (JSON-lines) — the dashboard's data source
v1/            the original internship submission, kept for the before/after story
WRITEUP.md     the honest project write-up
ARCHITECTURE.md  this file
```

### `stem/` — the core (domain-agnostic)
- **`types.py`** — the shared vocabulary, all neutral dataclasses:
  - `Task(id, prompt, metadata)` — one unit of work. `prompt` = what the agent reads.
  - `Tool(name, description, parameters, func)` — a capability the agent can pick up
    (`parameters` is a JSON schema; `func` is the real code that runs).
  - `AgentConfig(system_prompt, tool_names, max_steps, notes)` + `.blank()` — the
    agent's specialization. `blank()` (empty prompt, no tools, 1 step) **is the "before."**
  - `Attempt(solution, transcript)` — what the execute phase produced.
  - `EvalResult(score, passed, total, detail)` — a ground-truth grade.
  - `EvolutionEvent(phase, task_id, data, timestamp)` — **one line in the run log.**
- **`domain.py`** — the **`Domain` seam** (the only thing the core talks to):
  `tasks()`, `start_session(task)`, `evaluate(task, attempt)`. Swap this and the same
  core works in a different world.
- **`llm.py`** — the **model seam**. `make_client(name)` returns an `AnthropicClient`
  or an `OpenAICompatClient` (Groq / OpenAI / DeepSeek), both with the same `respond(...)`
  method. Runs at `temperature=0` for reproducibility. Aliases: `haiku`, `sonnet`,
  `opus`, `groq-8b`, `groq-70b`.
- **`loop.py`** — the **heart**:
  - `run_episode(...)` — the multi-step tool-use loop: send the prompt + tools to the
    model; if it calls a tool, run it and feed the result back; repeat until it stops
    or hits `max_steps`. Returns the answer + a full **transcript**.
  - `StemAgent.run(task, config)` — one pass (configure → execute → evaluate).
  - `StemAgent.evolve(task, observation)` — the **self-configuration** call.
  - `StemAgent.autonomous_run(task)` — **observe → evolve → execute**. The thesis.

### `domains/code/` — the code world
- **`runner.py`** — the honest grader. `run_tests(code, task_dir)` writes the code +
  the task's tests into a throwaway temp folder, runs **pytest in a subprocess** under
  a timeout, and returns the pass-rate. The agent's code is the only input.
- **`domain.py`** — `CodeDomain` (implements the seam) + `_CodeSession` (holds the two
  tools and the current candidate code).
- **`run.py`** — the CLI: `--compare`, `--auto`, `--model`, `--task`, `--repeats`,
  `--show`. Runs the agent and writes the event log to `runs/`.
- **`tasks/task_XX/`** — each task: `task.md` (the prompt — deliberately vague),
  `tests.py` (the hidden grader), `_reference.py` (a correct solution used only to
  count tests + sanity-check; the agent never sees it).

---

## 3. The flow, step by step (technical + plain)

Using `task_05_format_duration`:

| phase | technical | plain |
|---|---|---|
| **task given** | the text of `task.md` is sent as the user message | we hand it a fuzzy ticket |
| **blank** | `run(task, AgentConfig.blank())`: one model call, no tools | it guesses once, alone |
| **evaluate** | `run_tests` → pytest in a subprocess → `passed/total` | we run real checks → 5/6 |
| **observe** | the blank result + the pytest failure text | it sees exactly what it got wrong |
| **evolve** | a model call returns JSON `{tool_names, max_steps, strategy}` → `AgentConfig` | it writes its own plan |
| **execute** | `run_episode` with tools: write → run → read → fix → retry | it works the loop until green |
| **evaluate** | `run_tests` on the final code → `passed/total` | real checks again → 6/6 |

The blank score is the "before"; the evolved score is the "after"; the gap is the result.

---

## 4. The tools — which, why, and could there be more

Today the code world gives the agent exactly **two** tools:

- **`write_solution(code)`** — save your code as the file that will be graded. *(act)*
- **`run_tests()`** — run the hidden checks against your saved code and see what
  passed and what failed. *(sense)*

**Why these two?** They're the minimum needed to *act* and to *get feedback* in this
world. `write_solution` lets the agent do the work; `run_tests` lets it see how it's
doing. Together they make "try → see → fix" possible — the essence of an agent.

**Why aren't they baked in?** A blank agent starts with **none selected**. *Choosing*
them is part of evolving — that's the difference from v1, which only ever reworded a
prompt. A blank agent (no tools, one shot) literally can't run the tests, so it can
only guess once.

**Could there be more?** Yes — and that's the most natural way to make it stronger.
The architecture already supports it: a tool is just a `Tool` object, and the agent
selects tools *by name*, so you can hand it a bigger toolbox and let it pick. Realistic
additions for the code world: `read_docs` / `web_search` (learn an unfamiliar API),
`lint` / `type_check`, `run_one_test` (targeted debugging), `read_file` / `list_files`
(multi-file projects), `run_code` (scratch experiments).

---

## 5. The tests & why this is honest

- The checks are `pytest` suites we wrote per task. They encode the real contract —
  **including edge cases the vague prompt leaves out**, which is what a one-shot blank
  misses but an iterating agent discovers.
- The agent never sees the *test source* — only the pass/fail *output* of `run_tests`.
- They run twice: as the agent's `run_tests` tool (for feedback) and in `evaluate`
  (for the official grade).
- **Why it's honest:** real code execution, objective pass/fail, **no LLM judging
  anything.** v1 used an LLM as judge and it rated everything ~9/10 — proving nothing.
  This is the core fix.

**Keeping the numbers trustworthy:** LLMs aren't fully deterministic even at
`temperature=0`, so a single run is noisy. We run at temperature 0 and average over
several runs (`--repeats N`), report the mean with the spread visible, and made the
runner crash-resilient (a rate limit or interrupt skips that model instead of losing
everything).

---

## 6. The retry loop — what it means

Inside Execute: **write → run tests → read failures → fix → run again**, bounded by
`max_steps`. It means the agent **self-corrects against real feedback** instead of
guessing once. There's also the bigger loop around it: blank fails → observe → evolve
→ re-execute. Both are real and both are in the logs.

> Honest scope: the "evolution" is **one self-configuration step plus the execution
> retry loop** — not a multi-generation evolutionary search. Don't imply many generations.

---

## 7. Future enhancements & real use cases

Right now this is a **scoped demonstrator**: one domain (code), a fixed task set, two
tools. Here's how it becomes genuinely useful — and *why* it's worth building.

**Near-term (still the code world):**
- **Bring-your-own task** — drop in your own `task.md` + `tests.py` and the agent
  solves *your* coding problem by iterating against *your* tests. That's already a
  useful thing: a self-correcting coding assistant.
- **A bigger toolbox** — add `web_search`/`read_docs` (so it can learn an unfamiliar
  library), a linter/type-checker, multi-file read/write, git. The agent chooses which
  it needs per task — the gains grow with the toolbox.
- **Leak-proof scoring** — split tests into a visible "dev" set the agent may run and a
  hidden "eval" set it's graded on, so it can't overfit to the tests it sees.

**The real promise — new domains (the blank core's whole point):**
The same core could be pointed at a different world just by writing a new `Domain`
(its tasks, its tools, and — the hard part — an honest success check):
- **Personal automation** — *"watch flight prices and alert me."* Tools: `http_request`,
  `schedule`, `send_notification`. Success = did it return a correct, fresh result.
- **Security** — *"audit this endpoint."* Tools: a scanner, a CVE lookup. Success = did
  it find the planted vulnerability.
- **Research** — *"summarize the approaches to X."* Tools: `web_search`, `fetch`.
  Success = fact-grounded checks.

The main engineering for each new domain is the **evaluator**: pytest is a clean ground
truth for code, but *"did you find a good flight"* is fuzzier, so every domain needs its
own honest measure of success. Real-world action (running code, hitting APIs) also needs
**stronger sandboxing** (containers, permissions) before it touches anything real. And a
natural upgrade is **persistent skills** — let the agent save a config it evolved (e.g.
"the coding specialist") and reuse it, building a library of evolved specialists instead
of starting blank every time.

**Why build this at all?** Most agents are hand-built for one job. This explores a
different bet: that a single *blank* agent can become whatever a task needs by reading
its environment and assembling its own tools and strategy — and that the gain can be
**measured honestly**. If that holds, then to support a new use case you write an
evaluator and some tools, and the *same* agent grows into it — instead of hand-coding a
brand-new agent every time.

---

## 8. How to run it

```bash
source .venv/bin/activate
# autonomous: the agent configures itself (the heart)
python -m domains.code.run --auto --model haiku --task task_05_format_duration --show
# before/after across models, averaged
python -m domains.code.run --compare --model haiku,sonnet --repeats 3
```
Every run writes a JSON-lines log to `runs/`, which is what a dashboard replays.
