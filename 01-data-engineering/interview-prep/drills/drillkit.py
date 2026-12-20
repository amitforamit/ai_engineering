"""drillkit: interactive SQL drills on DuckDB, for Jupyter / VS Code notebooks.

In a notebook (kernel "Python (ai_engineering)"):

    import drillkit as dk
    dk.start("01")                 # load drill 01's tables and exercises

    %%sql                          # run any SQL; results show as a table
    SELECT * FROM emp

    %%sql --check 1.1              # your answer to exercise 1.1, graded against the hidden solution
    SELECT ...

    dk.hint("1.1")                 # next hint (call again for more)
    dk.solution("1.1")             # model answer + why it works
    dk.progress()                  # scoreboard (saved in drill-progress.json)
    dk.reset()                     # rebuild this drill's tables if you broke them
"""
from __future__ import annotations

import datetime as _dt
import decimal as _dec
import json as _json
import re as _re
import shlex as _shlex
from pathlib import Path as _Path

import duckdb as _duckdb

try:
    from IPython import get_ipython as _get_ipython
    from IPython.display import Markdown as _Markdown
    from IPython.display import display as _display
except ImportError:  # plain Python: print instead of rich display
    _get_ipython = None

    def _display(x):
        print(x)

    def _Markdown(s):
        return s

from drill_tasks import DRILLS

con: _duckdb.DuckDBPyConnection | None = None
_drill: dict | None = None
_drill_id: str | None = None
_hints_shown: dict[str, int] = {}
_PROGRESS_FILE = _Path(__file__).with_name("drill-progress.json")


# ---------------------------------------------------------------- setup
def start(drill_id: str) -> None:
    """Create a fresh in-memory DuckDB with this drill's tables and register %%sql."""
    global con, _drill, _drill_id
    if drill_id not in DRILLS:
        raise ValueError(f"Unknown drill {drill_id!r}; choose one of {sorted(DRILLS)}")
    _drill, _drill_id = DRILLS[drill_id], drill_id
    con = _duckdb.connect()
    reset(quiet=True)
    _register_magic()
    tables = [r[0] for r in con.execute("SELECT table_name FROM information_schema.tables ORDER BY 1").fetchall()]
    done = _load_progress().get(drill_id, {})
    n_done = sum(1 for t in _drill["tasks"] if done.get(t, {}).get("passed"))
    _say(f"**{_drill['title']}** is ready. Tables: {', '.join(f'`{t}`' for t in tables)}.  "
         f"Exercises: {len(_drill['tasks'])} ({n_done} already passed).")


def reset(quiet: bool = False) -> None:
    """Rebuild the drill's tables from scratch."""
    _need()
    con.execute(_drill["setup"])
    if not quiet:
        _say("Tables rebuilt.")


# ---------------------------------------------------------------- running SQL
def sql(query: str):
    """Run SQL and return a pandas DataFrame (or None for statements without a result)."""
    _need()
    rel = con.sql(query)
    return None if rel is None else rel.df()


def _register_magic() -> None:
    ip = _get_ipython() if _get_ipython else None
    if ip is None:
        return

    def sql_magic(line: str, cell: str):
        args = _shlex.split(line or "")
        check_id = save_as = None
        i = 0
        while i < len(args):
            if args[i] == "--check" and i + 1 < len(args):
                check_id = args[i + 1]
                i += 2
            elif args[i] == "--save" and i + 1 < len(args):
                save_as = args[i + 1]
                i += 2
            else:
                i += 1
        if _is_blank(cell):
            _say("✏️ Write your SQL in this cell, then run it again.")
            return None
        if check_id:
            check(check_id, cell)
            return None
        try:
            df = sql(cell)
        except _duckdb.Error as e:
            _rollback()
            _say(f"❌ **SQL error:** `{_short(e)}`")
            return None
        if df is None:
            _say("✔️ Done.")
            return None
        if save_as:
            ip.user_ns[save_as] = df
        _display(df)
        return None

    ip.register_magic_function(sql_magic, magic_kind="cell", magic_name="sql")


# ---------------------------------------------------------------- grading
def check(task_id: str, query: str) -> bool:
    """Grade a query for an exercise. Used by `%%sql --check ID`, or call directly."""
    _need()
    task = _task(task_id)
    kind = task.get("kind", "result")
    try:
        expected = _run_task(task, task["solution"])
    except _duckdb.Error as e:   # a bug in the drill itself
        _say(f"⚠️ The drill's own solution failed: `{_short(e)}`")
        return False
    try:
        got = _run_task(task, query)
    except _duckdb.Error as e:
        _rollback()
        _say(f"❌ **SQL error:** `{_short(e)}`\n\nFix it and run again, or try `dk.hint('{task_id}')`.")
        _record(task_id, False)
        return False

    ok, details = _compare(got, expected, ordered=task.get("ordered", False))
    if ok:
        msg = f"✅ **Correct!** ({task_id}: {task['title']})"
        if kind == "state":
            msg += "  Your statement left the table in exactly the expected state"
            msg += f" (run {task.get('repeat', 1)}×)." if task.get("repeat", 1) > 1 else "."
        if task.get("takeaway"):
            msg += f"\n\n**Takeaway:** {task['takeaway']}"
        _say(msg)
    else:
        what = "the table after your statement" if kind == "state" else "your result"
        _say(f"❌ **Not yet** ({task_id}). Comparing {what} with the expected one:\n\n{details}\n\n"
             f"Try `dk.hint('{task_id}')`, or `dk.solution('{task_id}')` if you're stuck.")
    if kind == "result":
        _display(_df(got))
    _record(task_id, ok)
    return ok


def _run_task(task: dict, query: str):
    """Return (columns, rows) for a task: the query's result, or the verify query after a state change."""
    if task.get("setup"):
        con.execute(_drill["setup"])      # fresh tables, then the task's starting state
        con.execute(task["setup"])
    if task.get("kind", "result") == "state":
        for _ in range(task.get("repeat", 1)):
            con.execute(query)
        cur = con.execute(task["verify"])
    else:
        cur = con.execute(query)
    cols = [d[0] for d in (cur.description or [])]
    return cols, cur.fetchall()


def _norm(v):
    if isinstance(v, bool) or v is None:
        return v
    if isinstance(v, (_dec.Decimal, float)):
        return round(float(v), 2)
    if isinstance(v, (_dt.date, _dt.datetime)):
        return v.isoformat()
    return v


def _num(v):
    """Numbers compare by value whatever their SQL type (INT vs DOUBLE vs DECIMAL)."""
    v = _norm(v)
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        f = round(float(v), 2)
        return int(f) if f.is_integer() else f
    return v


def _key(row):
    return tuple((0, "") if x is None else (1, repr(x)) for x in row)


def _compare(got, expected, ordered=False):
    gcols, grows = got
    ecols, erows = expected
    if len(gcols) != len(ecols):
        return False, (f"- Your result has **{len(gcols)} column(s)** ({', '.join(gcols)}); "
                       f"expected **{len(ecols)}** ({', '.join(ecols)}).")
    g = [tuple(_num(x) for x in r) for r in grows]
    e = [tuple(_num(x) for x in r) for r in erows]
    if ordered:
        if g == e:
            return True, ""
        if sorted(g, key=_key) == sorted(e, key=_key):
            return False, "- The rows are right but in the **wrong order**: check your `ORDER BY`."
    elif sorted(g, key=_key) == sorted(e, key=_key):
        return True, ""
    lines = [f"- You returned **{len(g)} row(s)**; expected **{len(e)}**."] if len(g) != len(e) else []
    missing, extra = list(e), []
    for r in g:
        if r in missing:
            missing.remove(r)
        else:
            extra.append(r)
    if missing:
        lines.append(f"- Missing (expected but not in yours): `{missing[:5]}`" + (" …" if len(missing) > 5 else ""))
    if extra:
        lines.append(f"- Unexpected (in yours but not expected): `{extra[:5]}`" + (" …" if len(extra) > 5 else ""))
    lines.append(f"- Expected columns, in order: `{', '.join(ecols)}`")
    return False, "\n".join(lines)


# ---------------------------------------------------------------- help
def hint(task_id: str) -> None:
    """Show the next hint for an exercise."""
    task = _task(task_id)
    hints = task.get("hints", [])
    n = _hints_shown.get(task_id, 0)
    if not hints:
        _say("No hints for this one. Try `dk.solution(...)`.")
        return
    n = min(n + 1, len(hints))
    _hints_shown[task_id] = n
    body = "\n".join(f"{i}. {h}" for i, h in enumerate(hints[:n], 1))
    more = "" if n == len(hints) else f"\n\n_(Run `dk.hint('{task_id}')` again for another hint.)_"
    _say(f"💡 **Hints for {task_id}** ({n}/{len(hints)}):\n\n{body}{more}")


def solution(task_id: str) -> None:
    """Show the model answer and the explanation."""
    task = _task(task_id)
    md = f"🔑 **Solution {task_id}: {task['title']}**\n\n```sql\n{task['solution'].strip()}\n```"
    if task.get("explain"):
        md += f"\n\n**Why it works:** {task['explain']}"
    if task.get("takeaway"):
        md += f"\n\n**Interview takeaway:** {task['takeaway']}"
    _say(md)
    _record(task_id, None, revealed=True)


def tasks() -> None:
    """List this drill's exercises."""
    _need()
    done = _load_progress().get(_drill_id, {})
    rows = ["| # | Exercise | Status |", "|---|---|---|"]
    for tid, t in _drill["tasks"].items():
        st = done.get(tid, {})
        mark = "✅" if st.get("passed") else ("👀 solution viewed" if st.get("revealed") else "·")
        rows.append(f"| {tid} | {t['title']} | {mark} |")
    _say("\n".join(rows))


def progress() -> None:
    """Scoreboard for all drills (saved between sessions)."""
    data = _load_progress()
    rows = ["| Drill | Passed | Last activity |", "|---|---|---|"]
    for did, d in DRILLS.items():
        p = data.get(did, {})
        passed = sum(1 for t in d["tasks"] if p.get(t, {}).get("passed"))
        last = max((v.get("at", "") for v in p.values()), default="")
        rows.append(f"| {did} · {d['title']} | {passed} / {len(d['tasks'])} | {last[:16].replace('T', ' ')} |")
    _say("\n".join(rows))


# ---------------------------------------------------------------- helpers
def _need():
    if con is None or _drill is None:
        raise RuntimeError('Run dk.start("01") (or the drill number) first.')


def _task(task_id: str) -> dict:
    _need()
    if task_id not in _drill["tasks"]:
        raise ValueError(f"No exercise {task_id!r} in this drill; see dk.tasks()")
    return _drill["tasks"][task_id]


def _is_blank(cell: str) -> bool:
    text = _re.sub(r"--[^\n]*", "", cell or "")
    text = _re.sub(r"/\*.*?\*/", "", text, flags=_re.S)
    return not text.strip()


def _rollback() -> None:
    """Leave no half-open transaction behind after an error."""
    try:
        con.execute("ROLLBACK")
    except _duckdb.Error:
        pass


def _short(e) -> str:
    return str(e).splitlines()[0][:300]


def _df(result):
    cols, rows = result
    import pandas as pd
    return pd.DataFrame(rows, columns=cols)


def _say(md: str) -> None:
    ip = _get_ipython() if _get_ipython else None
    if ip is None or not hasattr(ip, "kernel"):   # plain Python / terminal: print readable text
        print(md.replace("**", ""))
    else:
        _display(_Markdown(md))


def _load_progress() -> dict:
    try:
        return _json.loads(_PROGRESS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _record(task_id: str, passed, revealed: bool = False) -> None:
    data = _load_progress()
    entry = data.setdefault(_drill_id, {}).setdefault(task_id, {})
    if passed is not None:
        entry["passed"] = bool(entry.get("passed")) or bool(passed)
        entry["attempts"] = entry.get("attempts", 0) + 1
    if revealed:
        entry["revealed"] = True
    entry["at"] = _dt.datetime.now().isoformat(timespec="seconds")
    try:
        _PROGRESS_FILE.write_text(_json.dumps(data, indent=1), encoding="utf-8")
    except OSError:
        pass
