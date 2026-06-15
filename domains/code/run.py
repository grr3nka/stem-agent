"""Run the stem agent over the code tasks and print scores.

  python -m domains.code.run                                          # blank baseline, default model
  python -m domains.code.run --compare                                # blank vs evolved
  python -m domains.code.run --compare --model haiku,sonnet,groq-8b   # compare across models
  python -m domains.code.run --compare --task task_06_slugify --show
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, replace
from datetime import datetime, timezone
from pathlib import Path

from stem.llm import DEFAULT_MODEL, make_client
from stem.loop import StemAgent
from stem.types import AgentConfig
from domains.code.domain import CodeDomain

RUNS_DIR = Path(__file__).resolve().parents[2] / "runs"

# The "strategy" half of evolution: tell the agent to iterate against the tests.
# On Monday the agent writes this itself; today we hand it over to prove the loop.
EVOLVED_PROMPT = (
    "You are solving a Python coding task graded by a hidden test suite. Work iteratively:\n"
    "1. Call write_solution with your full module source.\n"
    "2. Call run_tests to see how many tests pass and read the failures.\n"
    "3. Fix the failures and write_solution again.\n"
    "Keep going until every test passes. Define exactly the names the task asks for."
)


def _evolved_config() -> AgentConfig:
    return AgentConfig(
        system_prompt=EVOLVED_PROMPT,
        tool_names=["write_solution", "run_tests"],
        max_steps=8,
        notes="manually configured - previews the evolve step",
    )


def _print_transcript(task_id: str, transcript: list[dict]) -> None:
    print(f"    -- {task_id}: {len(transcript)} step(s) --")
    for s in transcript:
        text = " ".join(s["text"].split())
        if text:
            print(f"    [{s['step']}] says: {text[:160]}")
        for a in s["actions"]:
            if a["tool"] == "write_solution":
                code = a["input"].get("code", "")
                print(f"    [{s['step']}] write_solution ({len(code)} chars): {' '.join(code.split())[:80]}...")
            else:
                first = a["result"].strip().splitlines()[0] if a["result"].strip() else ""
                print(f"    [{s['step']}] {a['tool']} -> {first[:120]}")


def _run_auto(agent: StemAgent, tasks, show: bool = False, repeats: int = 1) -> tuple[float, float]:
    print("\n=== autonomous (the agent configures itself) ===")
    blanks, evolveds = [], []
    for task in tasks:
        b_runs, e_runs, cfg = [], [], None
        for _ in range(repeats):
            blank_r, cfg, evolved_r = agent.autonomous_run(task)
            b_runs.append(blank_r.score)
            e_runs.append(evolved_r.score)
        bm, em = sum(b_runs) / len(b_runs), sum(e_runs) / len(e_runs)
        blanks.append(bm)
        evolveds.append(em)
        print(f"  {task.id:<26} blank {bm:>4.0%} -> evolved {em:>4.0%}   chose tools={cfg.tool_names} steps={cfg.max_steps}")
        if show and cfg.system_prompt:
            print(f"      strategy it wrote: {' '.join(cfg.system_prompt.split())[:160]}")
    b_avg = sum(blanks) / len(blanks) if blanks else 0.0
    e_avg = sum(evolveds) / len(evolveds) if evolveds else 0.0
    print(f"  {'AVERAGE':<26} blank {b_avg:>4.0%} -> evolved {e_avg:>4.0%}")
    return b_avg, e_avg


def _run(agent: StemAgent, tasks, config: AgentConfig, label: str, show: bool = False, repeats: int = 1) -> float:
    print(f"\n=== {label} ===")
    means = []
    for task in tasks:
        runs, last = [], None
        for _ in range(repeats):
            last, result = agent.run(task, config)
            runs.append(result.score)
        mean = sum(runs) / len(runs)
        means.append(mean)
        if repeats > 1:
            spread = " ".join(f"{x:.0%}" for x in runs)
            print(f"  {task.id:<26} mean {mean:>4.0%}   [{spread}]")
        else:
            print(f"  {task.id:<26} {runs[0]:.0%}")
            if show:
                _print_transcript(task.id, last.transcript)
    avg = sum(means) / len(means) if means else 0.0
    print(f"  {'AVERAGE':<26} {avg:.0%}")
    return avg


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Run the stem agent over the code tasks.")
    parser.add_argument("--evolved", action="store_true", help="run the manual evolved config instead of blank")
    parser.add_argument("--compare", action="store_true", help="run blank and evolved side by side")
    parser.add_argument("--task", help="run only these task ids (comma-separated)")
    parser.add_argument("--model", help="model(s), comma-separated; aliases: haiku, sonnet, opus, groq-8b, groq-70b")
    parser.add_argument("--show", action="store_true", help="print the agent's step-by-step transcript")
    parser.add_argument("--repeats", type=int, default=1, help="run each task N times and average (tames sampling variance)")
    parser.add_argument("--auto", action="store_true", help="autonomous mode: the agent observes, then configures itself")
    args = parser.parse_args(argv)

    domain = CodeDomain()
    tasks = domain.tasks()
    if args.task:
        wanted = {x.strip() for x in args.task.split(",")}
        tasks = [t for t in tasks if t.id in wanted] or tasks

    model_names = [m.strip() for m in args.model.split(",")] if args.model else [DEFAULT_MODEL]
    events = []
    summary = []  # (model, blank_avg, evolved_avg)
    try:
        for name in model_names:
            print(f"\n########## model: {name} ##########")
            blank = evolved = None
            try:
                agent = StemAgent(
                    domain,
                    make_client(name),
                    on_event=lambda e, m=name: events.append(replace(e, data={**e.data, "model": m})),
                )
                if args.auto:
                    blank, evolved = _run_auto(agent, tasks, show=args.show, repeats=args.repeats)
                else:
                    if args.compare or not args.evolved:
                        blank = _run(agent, tasks, AgentConfig.blank(), "blank baseline", show=args.show, repeats=args.repeats)
                    if args.compare or args.evolved:
                        evolved = _run(agent, tasks, _evolved_config(), "evolved agent (manual preview)", show=args.show, repeats=args.repeats)
            except Exception as exc:  # e.g. a rate limit - don't sink the other models
                print(f"\n  !! {name} stopped: {type(exc).__name__}: {str(exc)[:160]}")
                print("  keeping partial results and moving on.")
            summary.append((name, blank, evolved))
    except KeyboardInterrupt:
        print("\n  ^C interrupted - showing results so far.")

    print("\n=== summary ===")
    for name, blank, evolved in summary:
        b = f"{blank:.0%}" if blank is not None else "-"
        e = f"{evolved:.0%}" if evolved is not None else "-"
        delta = f"(+{evolved - blank:.0%})" if (blank is not None and evolved is not None) else ""
        print(f"  {name:<18} blank {b:>5}   evolved {e:>5}   {delta}")

    RUNS_DIR.mkdir(exist_ok=True)
    log = RUNS_DIR / f"{datetime.now(timezone.utc):%Y%m%dT%H%M%S}.jsonl"
    with log.open("w") as f:
        for event in events:
            f.write(json.dumps(asdict(event)) + "\n")
    print(f"\nevents -> {log.relative_to(RUNS_DIR.parent)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
