#!/usr/bin/env python3
"""Local course server: serves the HTML site and stores session progress in a course DB.

    course serve                             # Windows, via the project .venv (or: course start)
    python tools/course_server.py            # opens http://127.0.0.1:8765 in your browser
    python tools/course_server.py --port 9000 --no-browser

- Database: curriculum/course.db (SQLite; standard library only, nothing to install).
  Tables: sessions (current status per session) and events (every click, with time).
- Mirrors, rewritten after every change so progress is visible in Git:
  curriculum/progress.csv (status/date_done/notes columns of the 189 days) and
  curriculum/session-progress.csv (every session: days, system design, Azure labs).
- If course.db is missing (e.g. a fresh clone on another PC), it is rebuilt from
  session-progress.csv on start.
- Listens on 127.0.0.1 only. Pages opened directly from disk also save here while the
  server runs on the default port (8765).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import re
import sqlite3
import sys
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "html"
CUR = ROOT / "curriculum"
DB = CUR / "course.db"
DAYS_CSV = CUR / "progress.csv"
SESS_CSV = CUR / "session-progress.csv"

FIELDS = ["session_id", "kind", "title", "status", "started_on", "partial_on", "completed_on", "notes", "updated_at"]
STATUSES = {"not_started", "started", "partial", "completed"}
ACTIONS = {"started", "partial", "completed", "reset"}
ID_RE = re.compile(r"^(day-\d{3}|SD-\d{2}|A\d{1,2})$")
DAY_STATUS = {"not_started": "todo", "started": "started", "partial": "partial", "completed": "done"}
LOCK = threading.Lock()


def connect() -> sqlite3.Connection:
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db() -> None:
    with connect() as con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id   TEXT PRIMARY KEY,
                kind         TEXT,
                title        TEXT,
                status       TEXT NOT NULL DEFAULT 'not_started',
                started_on   TEXT,
                partial_on   TEXT,
                completed_on TEXT,
                notes        TEXT,
                updated_at   TEXT
            );
            CREATE TABLE IF NOT EXISTS events (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id  TEXT NOT NULL,
                action      TEXT NOT NULL,
                on_date     TEXT,
                notes       TEXT,
                recorded_at TEXT NOT NULL
            );
        """)
        empty = con.execute("SELECT count(*) FROM sessions").fetchone()[0] == 0
        if empty and SESS_CSV.exists():
            with open(SESS_CSV, encoding="utf-8-sig", newline="") as f:
                rows = [r for r in csv.DictReader(f) if ID_RE.match(r.get("session_id", ""))]
            for r in rows:
                upsert(con, {k: (r.get(k) or None) for k in FIELDS})
            print(f"Rebuilt course.db from {SESS_CSV.name}: {len(rows)} sessions")


def upsert(con: sqlite3.Connection, rec: dict) -> None:
    con.execute(f"INSERT OR REPLACE INTO sessions ({', '.join(FIELDS)}) VALUES ({', '.join('?' for _ in FIELDS)})",
                [rec.get(k) for k in FIELDS])


def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def valid_date(s) -> str | None:
    if not s:
        return None
    try:
        return dt.date.fromisoformat(str(s)[:10]).isoformat()
    except ValueError:
        return None


def get(con: sqlite3.Connection, sid: str) -> dict:
    row = con.execute("SELECT * FROM sessions WHERE session_id = ?", (sid,)).fetchone()
    return dict(row) if row else {**{k: None for k in FIELDS}, "session_id": sid, "status": "not_started"}


def apply_change(sid: str, body: dict) -> dict:
    action = body.get("status")
    if action is not None and action not in ACTIONS:
        raise ValueError(f"status must be one of {sorted(ACTIONS)}")
    day = valid_date(body.get("date")) or dt.date.today().isoformat()
    with LOCK, connect() as con:
        rec = get(con, sid)
        for k in ("kind", "title"):
            if body.get(k):
                rec[k] = str(body[k])[:300]
        if action == "reset":
            rec.update(status="not_started", started_on=None, partial_on=None, completed_on=None)
        elif action:
            rec["status"] = action
            rec[f"{action}_on"] = day
            if not rec["started_on"]:
                rec["started_on"] = day
        if "notes" in body:
            rec["notes"] = str(body["notes"] or "")[:5000] or None
        rec["updated_at"] = now()
        upsert(con, rec)
        con.execute("INSERT INTO events (session_id, action, on_date, notes, recorded_at) VALUES (?, ?, ?, ?, ?)",
                    (sid, action or "note", day, body.get("notes"), rec["updated_at"]))
    export()
    return rec


def import_record(sid: str, body: dict) -> dict:
    """Merge progress kept in a browser (file:// mode) into the DB; the newer record wins."""
    with LOCK, connect() as con:
        cur = get(con, sid)
        incoming = str(body.get("updated_at") or "")
        if cur["updated_at"] and cur["updated_at"] >= incoming:
            return cur
        rec = {**cur}
        status = body.get("status") if body.get("status") in STATUSES else cur["status"]
        rec.update(status=status,
                   kind=str(body.get("kind") or cur["kind"] or "")[:50] or None,
                   title=str(body.get("title") or cur["title"] or "")[:300] or None,
                   started_on=valid_date(body.get("started_on")),
                   partial_on=valid_date(body.get("partial_on")),
                   completed_on=valid_date(body.get("completed_on")),
                   notes=(str(body.get("notes") or "")[:5000] or None),
                   updated_at=incoming[:19] or now())
        upsert(con, rec)
        con.execute("INSERT INTO events (session_id, action, on_date, notes, recorded_at) VALUES (?, 'import', ?, ?, ?)",
                    (sid, rec["completed_on"] or rec["partial_on"] or rec["started_on"], rec["notes"], now()))
    export()
    return rec


def all_records() -> dict:
    with connect() as con:
        return {r["session_id"]: dict(r) for r in con.execute("SELECT * FROM sessions ORDER BY session_id")}


def write_csv(path: Path, header: list[str], rows: list[dict]) -> None:
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def export() -> None:
    recs = all_records()
    write_csv(SESS_CSV, FIELDS, [{k: (r.get(k) or "") for k in FIELDS} for r in recs.values()])
    if DAYS_CSV.exists():
        with open(DAYS_CSV, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            header, rows = reader.fieldnames, list(reader)
        for row in rows:
            rec = recs.get(f"day-{int(row['day']):03d}")
            if rec:
                row["status"] = DAY_STATUS.get(rec["status"], "todo")
                row["date_done"] = rec["completed_on"] or ""
                row["notes"] = rec["notes"] or ""
        write_csv(DAYS_CSV, header, rows)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HTML), **kwargs)

    def log_message(self, fmt, *args):          # keep the console quiet except for API calls
        if "/api/" in (self.path or ""):
            sys.stderr.write("%s  %s\n" % (self.log_date_time_string(), fmt % args))

    def _json(self, code: int, obj) -> None:
        data = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self._cors()
        self.end_headers()
        self.wfile.write(data)

    def _cors(self) -> None:
        # Pages opened straight from disk (file://) send Origin "null"; let them reach the API
        # so their progress is saved too. Same-origin pages send no Origin check and need none.
        if self.headers.get("Origin") == "null":
            self.send_header("Access-Control-Allow-Origin", "null")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Vary", "Origin")

    def do_OPTIONS(self):
        self.send_response(204 if self.path.startswith("/api/") and self._local_host() else 403)
        self._cors()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _local_host(self) -> bool:                 # refuse requests addressed to other host names
        host = (self.headers.get("Host") or "").split(":")[0]
        return host in ("127.0.0.1", "localhost")

    def do_GET(self):
        path = urlparse(self.path).path
        if path.startswith("/api/"):
            if not self._local_host():
                return self._json(403, {"error": "forbidden"})
            if path == "/api/health":
                return self._json(200, {"ok": True, "db": str(DB)})
            if path == "/api/progress":
                return self._json(200, all_records())
            m = re.fullmatch(r"/api/progress/([^/]+)", path)
            if m and ID_RE.match(unquote(m.group(1))):
                with connect() as con:
                    return self._json(200, get(con, unquote(m.group(1))))
            return self._json(404, {"error": "not found"})
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        if not self._local_host():
            return self._json(403, {"error": "forbidden"})
        m = re.fullmatch(r"/api/progress/([^/]+?)(/import)?", path)
        if not m or not ID_RE.match(unquote(m.group(1))):
            return self._json(404, {"error": "unknown session id"})
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            return self._json(415, {"error": "send JSON"})
        try:
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(min(length, 100_000)) or b"{}")
            if not isinstance(body, dict):
                raise ValueError("body must be a JSON object")
            sid = unquote(m.group(1))
            rec = import_record(sid, body) if m.group(2) else apply_change(sid, body)
            return self._json(200, rec)
        except (ValueError, json.JSONDecodeError) as e:
            return self._json(400, {"error": str(e)})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    args = ap.parse_args()
    if not (HTML / "index.html").exists():
        print("html/ not built yet: run  course build  (or python tools/build_html.py) first")
        return 1
    init_db()
    export()
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Course site: {url}\nMy progress: {url}curriculum/MY-PROGRESS.html\nDatabase:    {DB}\nPress Ctrl+C to stop.")
    if not args.no_browser:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
