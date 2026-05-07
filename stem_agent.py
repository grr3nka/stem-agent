# stem_agent.py
# JetBrains AI Engineering test task: stem agent
# Author: Nikita Matiushchenko

# The idea: a stem agent doesn't know what it is yet. You give it a task class
# (like "Deep Research" or "Code Review") and it figures out how that kind of
# task is usually solved, writes its own specialized prompt, runs the task,
# checks how well it did, and if the result isn't good enough, tries again.
#
# I'm using Groq with Llama 3.3 70B because it's free and fast enough for
# this scale of experiment. The same code would work with OpenAI by swapping
# the client.

from groq import Groq

client = Groq()
MODEL = "llama-3.3-70b-versatile"


def ask(messages):
    # Tiny helper so I don't repeat the same boilerplate 6 times.
    response = client.chat.completions.create(model=MODEL, messages=messages)
    return response.choices[0].message.content


def evaluate(task_input, result):
    # Using a separate LLM call as a judge. Not perfect (same model evaluating
    # itself) but better than counting word lengths or formatting markers.
    # I noticed during testing the scores end up clustered around 9/10 which
    # is itself a useful finding (LLMs are too generous when judging themselves).
    messages = [
        {"role": "system", "content": "You are an objective evaluator. Score responses honestly."},
        {"role": "user", "content": f"""Task given to the agent:
{task_input}

Agent response:
{result}

Score this response from 1-10 based on:
- Accuracy and depth of content
- Structure and clarity
- Coverage of the topic

Reply in this exact format:
SCORE: [number]
REASON: [one sentence]"""}
    ]
    response = ask(messages)

    # Quick parse. If the model decides to format weirdly, fall back to a neutral score instead of crashing the whole run.
    try:
        lines = response.strip().split("\n")
        score = int(lines[0].replace("SCORE:", "").strip())
        reason = lines[1].replace("REASON:", "").strip()
    except Exception:
        score = 5
        reason = "Could not parse evaluation"

    return score, reason


def stem_agent(task_class, task_input):
    # The actual stem agent. Five phases:
    #   1. Observe: learn how this kind of task is usually solved
    #   2. Configure: write its own system prompt for this task class
    #   3. Execute: run the actual task using that prompt
    #   4. Evaluate: score the result
    #   5. Iterate (only if needed): refine the prompt and try once more
    print(f"\n{'='*50}")
    print(f"STEM AGENT | Task class: {task_class}")
    print(f"{'='*50}")

    # Phase 1
    print("\nPHASE 1: Learning how this task class works...")
    strategy = ask([
        {"role": "system", "content": "You are an expert in AI agent design. Be concise."},
        {"role": "user", "content": f"""For the task class: '{task_class}'

1. What steps are typically involved?
2. What does a high-quality result look like?
3. What are the most common mistakes to avoid?

Max 150 words."""}
    ])
    print(f"Strategy learned:\n{strategy}\n")

    # Phase 2
    # The agent uses what it just learned to write its own system prompt. This is the "becoming" part of the stem cell metaphor.
    print("PHASE 2: Self-configuring specialized prompt...")
    specialized_prompt = ask([
        {"role": "system", "content": "You are an expert in AI agent design. Be concise."},
        {"role": "user", "content": f"""Based on this strategy for '{task_class}':

{strategy}

Write a focused system prompt for an agent specialized in this exact task class.
Max 120 words."""}
    ])
    print(f"Specialized prompt:\n{specialized_prompt}\n")

    # Phase 3
    print("PHASE 3: Executing task...")
    result = ask([
        {"role": "system", "content": specialized_prompt},
        {"role": "user", "content": task_input}
    ])

    # Phase 4
    print("PHASE 4: Evaluating result...")
    score, reason = evaluate(task_input, result)
    print(f"Score: {score}/10 — {reason}\n")

    # Phase 5: the safeguard the task description mentioned (the stem cell that pulls itself back if something goes wrong mid-transformation).
    # If the score is below 7, the agent looks at what went wrong and rewrites its own prompt. Only one retry — otherwise this could loop forever.
    if score < 7:
        print("PHASE 5: Score too low: refining and retrying...")
        refined_prompt = ask([
            {"role": "system", "content": "You are an expert in AI agent design."},
            {"role": "user", "content": f"""This specialized prompt produced a low-quality result (score {score}/10):

PROMPT:
{specialized_prompt}

RESULT:
{result}

EVALUATOR FEEDBACK:
{reason}

Rewrite the prompt to fix the issues. Max 120 words."""}
        ])
        print(f"Refined prompt:\n{refined_prompt}\n")

        result = ask([
            {"role": "system", "content": refined_prompt},
            {"role": "user", "content": task_input}
        ])

        score, reason = evaluate(task_input, result)
        print(f"Score after refinement: {score}/10 — {reason}\n")
        specialized_prompt = refined_prompt

    return {
        "strategy": strategy,
        "specialized_prompt": specialized_prompt,
        "result": result,
        "score": score,
        "reason": reason
    }


def baseline(task_input):
    # Same task, but with a raw LLM call. No phases, no self-configuration.
    # This is the "before" we compare against.
    print("\n--- BASELINE (raw LLM, no stem agent) ---")
    result = ask([{"role": "user", "content": task_input}])
    score, reason = evaluate(task_input, result)
    print(f"Baseline result:\n{result}\n")
    print(f"Baseline score: {score}/10 — {reason}\n")
    return result, score


if __name__ == "__main__":
    # Three different task classes. The point is to show the agent generates genuinely different strategies and prompts for each one: not that the numerical score always goes up.
    test_cases = [
        {
            "task_class": "Deep Research",
            "task_input": "Research the main approaches to reducing hallucinations in large language models. Summarize the top 3 methods with their tradeoffs."
        },
        {
            "task_class": "Code Review",
            "task_input": "Review this Python function and identify issues:\n\ndef get_user(id):\n    users = db.query('SELECT * FROM users')\n    for u in users:\n        if u['id'] == id:\n            return u"
        },
        {
            "task_class": "Security Audit",
            "task_input": "Audit this login endpoint for security vulnerabilities:\n\n@app.route('/login', methods=['POST'])\ndef login():\n    username = request.form['username']\n    password = request.form['password']\n    query = f\"SELECT * FROM users WHERE username='{username}' AND password='{password}'\"\n    user = db.execute(query).fetchone()\n    if user:\n        session['user'] = username\n        return redirect('/dashboard')\n    return 'Invalid credentials'"
        }
    ]

    results_summary = []

    for test in test_cases:
        print(f"\n{'#'*60}")
        print(f"TASK CLASS: {test['task_class']}")
        print(f"{'#'*60}")

        baseline_result, baseline_score = baseline(test["task_input"])
        stem_result = stem_agent(test["task_class"], test["task_input"])

        results_summary.append({
            "task_class": test["task_class"],
            "baseline_score": baseline_score,
            "stem_score": stem_result["score"],
            "improvement": stem_result["score"] - baseline_score
        })

    # Comparison table at the end. Easier to skim than scrolling through logs.
    print("\n" + "="*60)
    print("FINAL COMPARISON")
    print("="*60)
    print(f"{'Task Class':<20} {'Baseline':>10} {'Stem Agent':>12} {'Delta':>8}")
    print("-"*60)
    for r in results_summary:
        print(f"{r['task_class']:<20} {r['baseline_score']:>10}/10 {r['stem_score']:>10}/10 {r['improvement']:>+7}")

    # Save a clean version to a file so I can reference it in the writeup.
    with open("output.txt", "w") as f:
        f.write("STEM AGENT — FINAL COMPARISON\n\n")
        for r in results_summary:
            f.write(f"Task class: {r['task_class']}\n")
            f.write(f"Baseline: {r['baseline_score']}/10\n")
            f.write(f"Stem agent: {r['stem_score']}/10\n")
            f.write(f"Improvement: {r['improvement']:+}\n\n")

    print("\nOutput saved to output.txt")