# Python interview mentorship — senior data engineer

Teaching standard: [detailed concepts, worked examples, context, and all steps](../../../MENTORING_GUIDE.md). This applies to every current and future lesson.

Practice for 30 minutes per session. The goal is to explain Python clearly, write correct code, and defend production tradeoffs in a senior data engineering interview.

## Practice environment

A Python virtual environment is available at `.venv` inside this folder. It isolates practice packages from other projects and includes `ipykernel` for notebook use.

From the repository root, activate it in PowerShell:

```powershell
.\01-data-engineering\tracks\python\.venv\Scripts\Activate.ps1
python --version
python 01-data-engineering/tracks/python/exercises/day_01.py
```

If activation is blocked by your shell policy, invoke its interpreter directly:

```powershell
.\01-data-engineering\tracks\python\.venv\Scripts\python.exe 01-data-engineering/tracks/python/exercises/day_01.py
```

For `scratchpd.ipynb`, select this environment's interpreter as the notebook kernel: `I:\Learning\ai_engineering\01-data-engineering\tracks\python\.venv\Scripts\python.exe`. Run `import sys; print(sys.executable)` in a cell to confirm the selection. Use `deactivate` to leave an activated terminal environment. The `.venv` directory is excluded from Git.

## Daily routine

| Minutes | Activity |
| --- | --- |
| 0–5 | Recall yesterday's ideas without notes; answer one interview question. |
| 5–12 | Learn one concept through a small example. |
| 12–25 | Solve a data engineering coding exercise and check edge cases. |
| 25–30 | Explain complexity and production tradeoffs; record feedback. |

Start with [Day 1](lessons/day_01.md), code in [the exercise](exercises/day_01.py), and update [progress](PROGRESS.md). Use [the roadmap](ROADMAP.md) for the sequence. This is a 30-session starting plan, not a promise of interview readiness in 30 days. Repeat topics when needed.

## How to work with your mentor

Return to this chat and say **“Start Python Day 1 — I have 30 minutes.”** For later sessions, say **“Continue my Python learning”** and share your latest solution or progress entry.

We will work one question at a time: you attempt it, I give a small hint if needed, then review correctness, clarity, complexity, and production implications. Solutions come after your attempt or when you ask. Each session ends with a short interview answer and the next practice target. Your progress file is the handoff between sessions.

Sessions begin when you message me; this folder does not create a daily reminder or automatically start lessons. Tell me your experience and target interview timeline during our first session so we can adjust difficulty.

## Working agreements

- Use standard-library Python for foundational exercises.
- Explain assumptions before coding and reason about empty, malformed, duplicate, and large inputs.
- Distinguish Python memory behavior from distributed execution behavior.
- Prefer readable, correct code before optimization; measure performance claims.
- Aim for a concise spoken answer, working code, and a reasoned tradeoff in each session.

Run the first exercise from the repository root:

```powershell
python 01-data-engineering/tracks/python/exercises/day_01.py
```

Its assertions will fail until you implement the function. They are practice checks, not a complete assessment.
