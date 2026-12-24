"""Build an HTML version of every Markdown file in this repository.

Usage (from the repository root):
    pip install markdown
    python tools/build_html.py

Output: html/ (open html/index.html in a browser). Re-run after editing any .md file.
- Mirrors the folder structure; links between .md files point to their .html pages.
- Links to other files (.py, .csv, .xlsx, folders) point back to the originals.
- Renders tables, code (syntax highlighting) and Mermaid diagrams (needs internet for those two).
- Checks every local link and #anchor, and prints any that are broken.
"""
from __future__ import annotations

import html as htmllib
import os
import csv
import re
import json
import shutil
import sys
from pathlib import Path

try:
    import markdown
except ImportError:
    sys.exit("Missing dependency: run  pip install markdown")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "html"
EXCLUDE_DIRS = {".git", ".venv", "venv", "node_modules", "html", "__pycache__",
                "llm-engineering", "coursera-assets", "course-repo", ".github", ".vscode", "tools"}

# Sidebar order: (section title, [paths relative to ROOT])
NAV = [
    ("Start here", ["README.md", "ROADMAP.md", "PROGRESS.md", "CLAUDE.md"]),
    ("Curriculum", ["curriculum/MY-PROGRESS.md", "curriculum/README.md", "curriculum/SYLLABUS.md", "curriculum/interview-question-log.md", "curriculum/AUTHORING_GUIDE.md"]),
    ("🏗️ Weekly system design", "curriculum/system-design/*.md"),
    ("📚 Resources and field notes", "curriculum/resources/*.md"),
    ("🏢 Company case studies", "curriculum/case-studies/*.md"),
    ("☁️ Azure labs ($10/month)", "curriculum/azure-labs/*.md"),
    ("__WEEKS__", "curriculum/phase-*/week-*"),
    ("🚀 AI FDE sub-project", ["ai-fde-forward-deployed-engineer-agentic-ai-architect/" + n for n in ("README.md", "COURSE-PLAN.md", "RESOURCES.md", "TIPS.md", "PROGRESS.md")]),
    ("Reference: interview prep", [
        "01-data-engineering/interview-prep/README.md",
        "01-data-engineering/interview-prep/01-concepts-cheatsheet.md",
        "01-data-engineering/interview-prep/02-question-bank.md",
        "01-data-engineering/interview-prep/03-sql-patterns.md",
        "01-data-engineering/interview-prep/04-spark-delta-performance.md",
        "01-data-engineering/interview-prep/05-scenarios.md",
        "01-data-engineering/interview-prep/06-system-design.md",
        "01-data-engineering/interview-prep/07-behavioral.md",
        "01-data-engineering/interview-prep/08-platform-map.md",
        "01-data-engineering/interview-prep/09-my-resources.md",
        "01-data-engineering/interview-prep/drills/README.md",
        "01-data-engineering/interview-prep/projects/portfolio-project.md",
    ]),
    ("Reference: question bank answers", "01-data-engineering/interview-prep/questions/*.md"),
    ("Reference: Databricks course", [
        "01-data-engineering/databricks-course/README.md",
        "01-data-engineering/databricks-course/docs/outline.md",
        "01-data-engineering/databricks-course/labs/lab-1.md",
        "01-data-engineering/databricks-course/labs/lab-2.md",
        "01-data-engineering/databricks-course/labs/lab-3.md",
        "01-data-engineering/databricks-course/labs/lab-4.md",
        "01-data-engineering/databricks-course/labs/lab-5.md",
        "01-data-engineering/databricks-course/labs/lab-6.md",
        "01-data-engineering/databricks-course/docs/capstone-project.md",
        "01-data-engineering/databricks-course/examples/README.md",
    ]),
    ("Reference: other", ["MENTORING_GUIDE.md", "01-data-engineering/README.md",
                          "01-data-engineering/LEARNING-PLAN.md", "02-ai-engineering/README.md"]),
    ("Reference: original tracks", "01-data-engineering/tracks/**/*.md"),
]


def gh_slug(text: str, sep: str = "-") -> str:
    """GitHub-style heading anchors, so the same #links work on GitHub and in the HTML."""
    s = text.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s, flags=re.UNICODE)
    return s.replace(" ", sep)


def find_md() -> list[Path]:
    files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for f in filenames:
            if f.lower().endswith(".md"):
                files.append(Path(dirpath, f))
    return sorted(files)


def out_path(md: Path) -> Path:
    rel = md.relative_to(ROOT)
    if rel.as_posix() == "README.md":
        return OUT / "index.html"
    return OUT / rel.with_suffix(".html")


def title_of(md: Path) -> str:
    for line in md.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return re.sub(r"[*`]", "", line[2:]).strip()
    return md.stem


SESSION_PATTERNS = [(re.compile(r"^(day-\d{3})"), "day"), (re.compile(r"^(SD-\d{2})"), "sd"), (re.compile(r"^(A\d{1,2})-"), "lab")]


def session_of(md: Path):
    """(session_id, kind) for pages that are trackable sessions, else None."""
    for rx, kind in SESSION_PATTERNS:
        m = rx.match(md.stem)
        if m:
            return m.group(1), kind
    return None


def build_manifest(md_files: list[Path]) -> list[dict]:
    """Every trackable session for the My progress page: 189 days, SD-01..27, Azure labs."""
    pages = {}
    for md in md_files:
        so = session_of(md)
        if so:
            pages[so[0]] = (md, out_path(md).relative_to(OUT).as_posix())
    out = []
    with open(ROOT / "curriculum/progress.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            sid = f"day-{int(r['day']):03d}"
            out.append({"id": sid, "kind": "day", "title": r["topic"],
                        "group": f"Week {r['week']} · {r['week_theme']}", "url": pages.get(sid, (None, None))[1]})
    sd = (ROOT / "curriculum/system-design/README.md").read_text(encoding="utf-8")
    for m in re.finditer(r"^\| \[?(SD-\d{2})\]?(?:\([^)]*\))? \| (\d+) \| ([^|]+?) \|", sd, re.M):
        out.append({"id": m.group(1), "kind": "sd", "title": m.group(3), "group": f"Week {m.group(2)}",
                    "url": pages.get(m.group(1), (None, None))[1]})
    az = (ROOT / "curriculum/azure-labs/README.md").read_text(encoding="utf-8")
    for m in re.finditer(r"^\| \[?\*\*(A\d{1,2})\*\*\]?(?:\([^)]*\))? \| ([^|]+?) \| ([^|]+?) \|", az, re.M):
        title = re.sub(r"[*`]", "", m.group(3)).split(":")[0].strip()
        out.append({"id": m.group(1), "kind": "lab", "title": title, "group": m.group(2),
                    "url": pages.get(m.group(1), (None, None))[1]})
    return out


def rel_url(target: Path, from_file: Path) -> str:
    return Path(os.path.relpath(target, from_file.parent)).as_posix()


def nav_entries(md_set: set[Path]) -> list[tuple[str, list[Path]]]:
    sections, used = [], set()
    expanded = []
    for title, spec in NAV:
        if title == "__WEEKS__":                      # one sidebar section per curriculum week folder
            for wk in sorted(ROOT.glob(spec)):
                if wk.is_dir():
                    label = re.sub(r"^week-0?(\d+)-?", r"Week \1 · ", wk.name).replace("-", " ").strip(" ·")
                    expanded.append((label.title().replace("Week", "Week"), wk.relative_to(ROOT).as_posix() + "/*.md"))
        else:
            expanded.append((title, spec))
    for title, spec in expanded:
        paths = sorted(ROOT.glob(spec)) if isinstance(spec, str) else [ROOT / p for p in spec]
        paths = [p for p in paths if p in md_set]
        used.update(paths)
        if paths:
            sections.append((title, paths))
    rest = sorted(md_set - used)
    if rest:
        sections.append(("Other pages", rest))
    return sections


CSS = """
:root{--bg:#fff;--fg:#1f2328;--muted:#59636e;--border:#d1d9e0;--side:#f6f8fa;--link:#0969da;--code:#f6f8fa;--accent:#e8f0fe}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--fg:#e6edf3;--muted:#9198a1;--border:#30363d;--side:#161b22;--link:#4493f8;--code:#161b22;--accent:#1f2a3a}}
*{box-sizing:border-box}body{margin:0;font:18px/1.65 -apple-system,Segoe UI,Roboto,Helvetica,Arial,sans-serif;color:var(--fg);background:var(--bg)}
a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline}
.layout{display:flex;min-height:100vh}
nav.side{width:320px;flex-shrink:0;background:var(--side);border-right:1px solid var(--border);padding:16px 14px;position:sticky;top:0;height:100vh;overflow-y:auto;font-size:15.5px}
nav.side .brand{font-weight:700;font-size:15px;margin-bottom:10px;display:block;color:var(--fg)}
nav.side h4{margin:16px 0 4px;font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted)}
nav.side ul{list-style:none;margin:0;padding:0}nav.side li a{display:block;padding:3px 8px;border-radius:6px;color:var(--fg)}
nav.side li a.current{background:var(--accent);font-weight:600}
nav.side input{width:100%;padding:6px 8px;border:1px solid var(--border);border-radius:6px;background:var(--bg);color:var(--fg)}
main{flex:1;min-width:0;padding:32px 40px 80px;max-width:none}
.crumb{font-size:13px;color:var(--muted);margin-bottom:12px}
h1,h2,h3{line-height:1.25;margin-top:1.6em}h1{margin-top:0;font-size:2em;border-bottom:1px solid var(--border);padding-bottom:.3em}
h2{font-size:1.5em;border-bottom:1px solid var(--border);padding-bottom:.3em}h3{font-size:1.2em}
.anchor{opacity:0;margin-left:6px;font-size:.8em}h2:hover .anchor,h3:hover .anchor{opacity:1}
table{border-collapse:collapse;margin:1em 0;display:block;overflow-x:auto;max-width:100%;font-size:17px}
th,td{border:1px solid var(--border);padding:6px 12px;vertical-align:top}th{background:var(--side)}
code{background:var(--code);padding:.15em .35em;border-radius:5px;font-size:88%;font-family:ui-monospace,Consolas,monospace}
pre{background:var(--code);padding:14px;border-radius:8px;overflow-x:auto;border:1px solid var(--border)}pre code{background:none;padding:0;font-size:15.5px}
pre.mermaid{background:var(--bg);text-align:center}
blockquote{margin:1em 0;padding:.5em 1em;border-left:4px solid var(--link);background:var(--side);color:var(--fg)}
details{border:1px solid var(--border);border-radius:8px;padding:8px 14px;margin:10px 0;background:var(--side)}
details summary{cursor:pointer;font-weight:600;color:var(--link)}details[open] summary{margin-bottom:8px}
.foot{margin-top:48px;font-size:13px;color:var(--muted);border-top:1px solid var(--border);padding-top:12px}
nav.side details.navsec{border:0;padding:0;margin:2px 0;background:none;border-radius:0}
nav.side details.navsec>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:6px;padding:5px 6px;border-radius:6px;font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);margin:0}
nav.side details.navsec>summary::-webkit-details-marker{display:none}
nav.side details.navsec>summary::before{content:"";flex-shrink:0;width:0;height:0;border-style:solid;border-width:4px 0 4px 6px;border-color:transparent transparent transparent currentColor;transition:transform .15s}
nav.side details.navsec[open]>summary::before{transform:rotate(90deg)}
nav.side details.navsec>summary:hover{background:var(--accent);color:var(--fg)}
nav.side details.navsec.has-current>summary{color:var(--link)}
nav.side details.navsec>summary .count{margin-left:auto;font-weight:400;font-size:11px;opacity:.7}
nav.side details.navsec ul{padding-left:12px;margin:2px 0 8px}
nav.side details.navsec ul.scroll{max-height:196px;overflow-y:auto;border-left:2px solid var(--border);padding-right:4px;scrollbar-width:thin}
nav.side .navtools{display:flex;gap:6px;margin:8px 0 6px}
nav.side .navtools button{flex:1;font-size:12px;padding:4px 6px;border:1px solid var(--border);border-radius:6px;background:var(--bg);color:var(--fg);cursor:pointer}
#navtoggle{position:fixed;top:10px;left:10px;z-index:20;width:34px;height:34px;border:1px solid var(--border);border-radius:8px;background:var(--side);color:var(--fg);font-size:18px;cursor:pointer;line-height:1}
nav.side{padding-top:52px}
body.navhidden nav.side{display:none}
body.navhidden main{padding-left:64px}
nav.side a.myprog{display:block;margin:0 0 10px;padding:5px 8px;border-radius:6px;background:var(--accent);color:var(--fg);font-weight:600;font-size:13px}
.session-tracker{border:1px solid var(--border);border-radius:10px;background:var(--side);padding:10px 14px;margin:0 0 22px;font-size:15.5px}
.st-row{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:4px 0}
.st-badge{padding:2px 10px;border-radius:999px;font-weight:600;font-size:13px;border:1px solid var(--border)}
.st-not_started{color:var(--muted)}.st-started{background:#dbeafe;color:#1e3a8a;border-color:#93c5fd}
.st-partial{background:#fef3c7;color:#78350f;border-color:#fcd34d}.st-completed{background:#dcfce7;color:#14532d;border-color:#86efac}
.st-dates{color:var(--muted);font-size:13px}
.st-btn{padding:4px 10px;border:1px solid var(--border);border-radius:6px;background:var(--bg);color:var(--fg);cursor:pointer;font-size:13px}
.st-btn:hover{border-color:var(--link)}.st-btn.st-active{outline:2px solid var(--link);font-weight:600}
.st-date,.st-note,.pg-filters select,.pg-filters input,.pg-table select{padding:4px 8px;border:1px solid var(--border);border-radius:6px;background:var(--bg);color:var(--fg);font-size:13px}
.st-note{flex:1;min-width:220px}
.st-mode{font-size:12px;color:var(--muted);margin-top:4px}.st-mode.st-local{color:#b45309}
.pg-cards{display:flex;flex-wrap:wrap;gap:12px;margin:12px 0}
.pg-card{flex:1;min-width:180px;border:1px solid var(--border);border-radius:10px;padding:12px;background:var(--side)}
.pg-k{font-size:12px;text-transform:uppercase;color:var(--muted);letter-spacing:.04em}.pg-v{font-size:24px;font-weight:700}
.pg-bar{height:6px;background:var(--border);border-radius:3px;margin:6px 0;overflow:hidden}.pg-bar span{display:block;height:100%;background:#16a34a}
.pg-s{font-size:12px;color:var(--muted)}.pg-next{font-size:15px}
.pg-filters{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.pg-table{font-size:13.5px}.pg-d,.pg-n{color:var(--muted);font-size:12.5px}
@media (prefers-color-scheme:dark){.st-started{background:#1e3a8a;color:#dbeafe}.st-partial{background:#78350f;color:#fef3c7}.st-completed{background:#14532d;color:#dcfce7}}
.dg-wrap{border:1px solid var(--border);border-radius:10px;margin:1em 0;background:var(--bg);overflow:hidden}
.dg-bar{display:flex;align-items:center;gap:6px;padding:6px 8px;border-bottom:1px solid var(--border);background:var(--side);font-size:12px}
.dg-btn{min-width:30px;height:28px;padding:0 8px;border:1px solid var(--border);border-radius:6px;background:var(--bg);color:var(--fg);cursor:pointer;font-size:15px;line-height:1}
.dg-btn:hover{border-color:var(--link)}
.dg-pct{min-width:44px;text-align:center;color:var(--muted)}
.dg-hint{margin-left:auto;color:var(--muted)}
.dg-view{position:relative;overflow:hidden;cursor:grab;touch-action:none;user-select:none}
.dg-view.dg-dragging{cursor:grabbing}
.dg-stage{transform-origin:0 0;display:block;will-change:transform}
.dg-stage pre.mermaid{margin:0;border:0;padding:16px}
.dg-wrap.dg-full{display:flex;flex-direction:column;border-radius:0;border:0;margin:0}
.dg-wrap.dg-full .dg-view{flex:1;height:auto}
.dg-wrap.dg-full .dg-stage{display:inline-block}
.dg-wrap.dg-full .dg-stage svg{max-width:none!important}
.dg-wrap.dg-max{position:fixed;inset:0;z-index:1000}
.dg-wrap:fullscreen{width:100vw;height:100vh;background:var(--bg)}
@media (max-width:600px){.dg-hint{display:none}}
@media (max-width:900px){.layout{display:block}nav.side{position:static;width:auto;height:auto}main{padding:20px}}
"""

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github.min.css" media="(prefers-color-scheme: light)">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github-dark.min.css" media="(prefers-color-scheme: dark)">
<style>{css}</style></head>
<body><button id="navtoggle" title="Show / hide navigation" aria-label="Toggle navigation">&#9776;</button><div class="layout">
<nav class="side"><a class="brand" href="{home}">AI &amp; Data Engineering</a><a class="myprog" href="{progress}">📊 My progress</a>
<input id="q" placeholder="Filter pages…">
<div class="navtools"><button type="button" id="expandall">Expand all</button><button type="button" id="collapseall">Collapse all</button></div>
{nav}</nav>
<main><div class="crumb">{crumb}</div>
{body}
<div class="foot">Generated from <a href="{src}">{src_name}</a>. Edit the .md file, then re-run <code>python tools/build_html.py</code>.</div>
</main></div>
<script>
(function(){{
  const KEY='navOpen', HKEY='navHidden';
  const store={{get(k){{try{{return sessionStorage.getItem(k)}}catch(e){{return null}}}},set(k,v){{try{{sessionStorage.setItem(k,v)}}catch(e){{}}}}}};
  const lstore={{get(k){{try{{return localStorage.getItem(k)}}catch(e){{return null}}}},set(k,v){{try{{localStorage.setItem(k,v)}}catch(e){{}}}}}};
  const secs=[...document.querySelectorAll('nav.side details.navsec')];
  // Collapsed by default; sections you open stay open while you browse in this tab.
  let open=[]; try{{open=JSON.parse(store.get(KEY)||'[]')}}catch(e){{}}
  secs.forEach(d=>{{ if(open.includes(d.dataset.sec)) d.open=true;
    d.addEventListener('toggle',()=>{{ if(q.value) return;
      store.set(KEY,JSON.stringify(secs.filter(x=>x.open).map(x=>x.dataset.sec))); }}); }});
  document.getElementById('expandall').onclick=()=>secs.forEach(d=>d.open=true);
  document.getElementById('collapseall').onclick=()=>secs.forEach(d=>d.open=false);
  // Filter: show matching pages and open their sections; clearing restores the previous state.
  const q=document.getElementById('q'); let saved=null;
  q.addEventListener('input',()=>{{
    const v=q.value.toLowerCase().trim();
    if(v && !saved) saved=secs.map(d=>d.open);
    secs.forEach((d,i)=>{{ let hit=0;
      d.querySelectorAll('li').forEach(li=>{{const m=!v||li.textContent.toLowerCase().includes(v)||d.dataset.sec.toLowerCase().includes(v); li.style.display=m?'':'none'; if(m)hit++;}});
      d.style.display=(!v||hit)?'':'none';
      if(v) d.open=hit>0; else if(saved) d.open=saved[i]; }});
    if(!v) saved=null; }});
  document.querySelectorAll('nav.side ul.scroll a.current').forEach(a=>{{const u=a.closest('ul');u.scrollTop=a.offsetTop-u.offsetTop-60;}});
  // Hide / show the whole panel (remembered across pages).
  if(lstore.get(HKEY)==='1') document.body.classList.add('navhidden');
  document.getElementById('navtoggle').onclick=()=>{{
    const h=document.body.classList.toggle('navhidden'); lstore.set(HKEY,h?'1':'0'); }};
}})();
</script>
<script src="{assets}sessions.js"></script><script src="{assets}tracker.js"></script><script src="{assets}diagram.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script>document.querySelectorAll('pre code').forEach(el=>{{if(!el.closest('pre.mermaid'))window.hljs&&hljs.highlightElement(el)}});</script>
<script type="module">import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.esm.min.mjs';
mermaid.initialize({{startOnLoad:false,theme:window.matchMedia('(prefers-color-scheme: dark)').matches?'dark':'default'}});
await mermaid.run({{querySelector:'pre.mermaid'}}).catch(e=>console.error(e));
if (window.enhanceDiagrams) window.enhanceDiagrams();</script>
</body></html>
"""

HREF_RE = re.compile(r'(href|src)="([^"]+)"')


def convert(md: Path, md_set: set[Path], sections) -> tuple[str, list[tuple[str, Path, str]]]:
    text = md.read_text(encoding="utf-8")
    conv = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc", "md_in_html"],
                             extension_configs={"toc": {"slugify": gh_slug, "permalink": "#",
                                                        "permalink_class": "anchor"}})
    body = conv.convert(text)
    # Mermaid code blocks → <pre class="mermaid">
    body = re.sub(r'<pre><code class="language-mermaid">(.*?)</code></pre>',
                  lambda m: f'<pre class="mermaid">{m.group(1)}</pre>', body, flags=re.S)
    me = out_path(md)
    links: list[tuple[str, Path, str]] = []

    def fix(m):
        attr, url = m.group(1), htmllib.unescape(m.group(2))
        if re.match(r"^[a-z]+:", url) or url.startswith("#") or url.startswith("//"):
            return m.group(0)
        path, _, frag = url.partition("#")
        target = (md.parent / path).resolve()
        if target.is_dir() and (target / "README.md") in md_set:
            target = target / "README.md"
        if target.suffix.lower() == ".md" and target in md_set:
            new = rel_url(out_path(target), me)
            links.append((url, out_path(target), frag))
        else:
            new = rel_url(target, me)          # original file or folder in the repo
            links.append((url, target, ""))
        return f'{attr}="{htmllib.escape(new + ("#" + frag if frag else ""))}"'

    body = HREF_RE.sub(fix, body)
    so = session_of(md)
    if so:
        body = (f'<div class="session-tracker" data-session="{so[0]}" data-kind="{so[1]}" '
                f'data-title="{htmllib.escape(title_of(md))}"></div>\n' + body)

    nav_html = []
    for title, paths in sections:
        items = []
        for p in paths:
            cls = ' class="current"' if p == md else ""
            items.append(f'<li><a{cls} href="{rel_url(out_path(p), me)}">{htmllib.escape(title_of(p))}</a></li>')
        cur = ' has-current' if md in paths else ""
        scl = ' class="scroll"' if len(paths) > 7 else ""
        t = htmllib.escape(title)
        nav_html.append(f'<details class="navsec{cur}" data-sec="{t}"><summary>{t}<span class="count">{len(paths)}</span></summary><ul{scl}>{"".join(items)}</ul></details>')
    rel = md.relative_to(ROOT).as_posix()
    page = PAGE.format(title=htmllib.escape(title_of(md)), css=CSS, home=rel_url(OUT / "index.html", me),
                       nav="".join(nav_html), crumb=htmllib.escape(rel), body=body,
                       src=rel_url(md, me), src_name=htmllib.escape(rel),
                       assets=rel_url(OUT / "assets", me) + "/", progress=rel_url(OUT / "curriculum/MY-PROGRESS.html", me))
    return page, links


def main() -> int:
    md_files = find_md()
    md_set = set(md_files)
    sections = nav_entries(md_set)
    (OUT / "assets").mkdir(parents=True, exist_ok=True)
    for asset in ("tracker.js", "diagram.js"):
        shutil.copyfile(ROOT / "tools/assets" / asset, OUT / "assets" / asset)
    manifest = build_manifest(md_files)
    (OUT / "assets/sessions.js").write_text("window.COURSE_SESSIONS = " + json.dumps(manifest, ensure_ascii=False, indent=0) + ";\n", encoding="utf-8")
    all_links = []
    for md in md_files:
        page, links = convert(md, md_set, sections)
        dst = out_path(md)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(page, encoding="utf-8")
        all_links += [(md, *lk) for lk in links]

    # Link check: targets exist, and #anchors exist in the target page
    ids_cache: dict[Path, set[str]] = {}
    broken = 0
    for md, url, target, frag in all_links:
        if not target.exists():
            broken += 1
            print(f"BROKEN  {md.relative_to(ROOT)} -> {url}")
            continue
        if frag and target.suffix == ".html":
            if target not in ids_cache:
                ids_cache[target] = set(re.findall(r'id="([^"]+)"', target.read_text(encoding="utf-8")))
            if frag not in ids_cache[target]:
                broken += 1
                print(f"ANCHOR  {md.relative_to(ROOT)} -> {url}")
    print(f"Built {len(md_files)} pages into {OUT.relative_to(ROOT)}/ | links checked: {len(all_links)} | broken: {broken}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
