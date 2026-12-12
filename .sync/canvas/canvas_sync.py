#!/usr/bin/env python3
"""Pull your current Canvas courses and assignments into the vault as markdown notes.

Writes:
  School/Canvas/Courses/<course name>.md
  School/Canvas/Assignments/<course code>/<assignment>.md

Every note it writes has `canvas-sync: true` in its frontmatter. Notes with that flag
are owned by this script: they are rewritten on each run and deleted when the
assignment or course disappears from Canvas. Anything else in the folder is left alone.

Environment:
  CANVAS_URL      e.g. https://oit.instructure.com            (required)
  CANVAS_TOKEN    Canvas access token                          (required)
  VAULT_TZ        time zone for due dates (default America/Los_Angeles)
  CANVAS_EXCLUDE  comma-separated words; courses whose name or code contains one are skipped
  VAULT_DIR       vault root (default: two folders above this script)

Standard library only, so it runs on any machine with Python 3.9+.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

BASE = os.environ.get("CANVAS_URL", "").rstrip("/")
TOKEN = os.environ.get("CANVAS_TOKEN", "")
TZ = ZoneInfo(os.environ.get("VAULT_TZ") or "America/Los_Angeles")
VAULT = Path(os.environ.get("VAULT_DIR") or Path(__file__).resolve().parents[2])
OUT = VAULT / "School" / "Canvas"
EXCLUDE = [w.strip().lower() for w in os.environ.get("CANVAS_EXCLUDE", "").split(",") if w.strip()]
MARKER = "canvas-sync: true"
DONE_STATES = {"submitted", "graded", "pending_review"}
NO_ONLINE_SUBMISSION = {"none", "on_paper", "not_graded", "external_tool_no_submission"}


class CanvasError(Exception):
    pass


def api(path, params=None):
    """GET every page of a Canvas list endpoint."""
    query = urllib.parse.urlencode({"per_page": 100, **(params or {})}, doseq=True)
    url = f"{BASE}/api/v1/{path}?{query}"
    items = []
    while url:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                items.extend(json.load(resp))
                url = next_page(resp.headers.get("Link", ""))
        except urllib.error.HTTPError as e:
            raise CanvasError(f"{e.code} on {path}") from None
    return items


def next_page(link_header):
    for part in link_header.split(","):
        m = re.match(r'\s*<([^>]+)>\s*;\s*rel="next"', part)
        if m:
            return m.group(1)
    return None


def parse_time(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def safe_name(s, limit=110):
    """A file name Obsidian, Windows, macOS and Linux all accept."""
    s = re.sub(r'[\\/:*?"<>|#^\[\]]', " ", s)
    s = re.sub(r"\s+", " ", s).strip(" .")
    return (s[:limit].rstrip(" .") or "Untitled")


def q(s):
    """A YAML double-quoted string (JSON strings are valid YAML)."""
    return json.dumps(s if s is not None else "", ensure_ascii=False)


def is_current(course, now):
    if course.get("access_restricted_by_date") or not course.get("name"):
        return False
    term = course.get("term") or {}
    end = parse_time(term.get("end_at")) or parse_time(course.get("end_at"))
    start = parse_time(term.get("start_at")) or parse_time(course.get("start_at"))
    if end and end < now:
        return False
    if start and start > now + timedelta(days=21):
        return False
    text = f'{course["name"]} {course.get("course_code", "")}'.lower()
    return not any(word in text for word in EXCLUDE)


def assignment_state(a):
    sub = a.get("submission") or {}
    types = set(a.get("submission_types") or [])
    submittable = not types or not types <= NO_ONLINE_SUBMISSION
    done = bool(
        sub.get("excused")
        or sub.get("submitted_at")
        or sub.get("workflow_state") in DONE_STATES
        and (sub.get("workflow_state") != "graded" or sub.get("score") is not None)
    )
    return {
        "submitted": done,
        "submittable": submittable,
        "missing": bool(sub.get("missing")),
        "late": bool(sub.get("late")),
        "score": sub.get("score"),
    }


def fmt_due(dt):
    if not dt:
        return "No due date"
    t = dt.astimezone(TZ)
    return f"{t:%a %b} {t.day}, {t.hour % 12 or 12}:{t:%M %p}"


def assignment_note(a, course, course_note, state):
    due = parse_time(a.get("due_at"))
    due_local = due.astimezone(TZ).isoformat(timespec="seconds") if due else ""
    points = a.get("points_possible")
    score = state["score"]
    status = "Submitted" if state["submitted"] else ("Missing" if state["missing"] else "Not submitted")
    if score is not None and points:
        status += f" · {score:g}/{points:g}"
    return f"""---
type: canvas-assignment
{MARKER}
course: {q(f"[[{course_note}]]")}
course_code: {q(course.get("course_code") or course["name"])}
title: {q(a["name"])}
due: {due_local}
points: {"" if points is None else f"{points:g}"}
submitted: {str(state["submitted"]).lower()}
submittable: {str(state["submittable"]).lower()}
missing: {str(state["missing"]).lower()}
late: {str(state["late"]).lower()}
score: {"" if score is None else f"{score:g}"}
url: {q(a.get("html_url"))}
---
# {a["name"]}

**Course:** [[{course_note}]] · **Due:** {fmt_due(due)} · **Status:** {status}

[Open in Canvas]({a.get("html_url", "")})

> [!note] Synced from Canvas
> This note is rewritten by the Canvas sync. Keep your own notes in a separate note that links here.
"""


def course_note(course, rows, done, total):
    url = f"{BASE}/courses/{course['id']}"
    pct = round(100 * done / total) if total else 0
    upcoming = [r for r in rows if not r["state"]["submitted"]]
    finished = [r for r in rows if r["state"]["submitted"]]

    def table(items):
        if not items:
            return "_None_\n"
        lines = ["| Due | Assignment | Points |", "|---|---|---|"]
        for r in items:
            pts = r["a"].get("points_possible")
            lines.append(f'| {fmt_due(r["due"])} | [[{r["path"]}\\|{safe_name(r["a"]["name"], 80)}]] | {"" if pts is None else f"{pts:g}"} |')
        return "\n".join(lines) + "\n"

    return f"""---
type: canvas-course
{MARKER}
course_id: {course["id"]}
code: {q(course.get("course_code") or course["name"])}
name: {q(course["name"])}
url: {q(url)}
assignments_total: {total}
assignments_done: {done}
progress: {pct}
---
# {course["name"]}

[Open in Canvas]({url}) · {done}/{total} assignments done

## To do
{table(upcoming)}
## Done
{table(finished)}
> [!note] Synced from Canvas
> This note is rewritten by the Canvas sync. Link your lecture notes to it with `course: "[[{safe_name(course["name"])}]]"`.
"""


def write(path, text, written, changed):
    written.add(path.resolve())
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    changed.append(path.relative_to(VAULT).as_posix())


def main():
    if not BASE or not TOKEN:
        sys.exit("Set CANVAS_URL and CANVAS_TOKEN (the token goes in the repo's Actions secrets).")
    now = datetime.now(timezone.utc)
    try:
        courses = api("courses", {"enrollment_state": "active", "enrollment_type": "student", "include[]": ["term"]})
    except CanvasError as e:
        hint = " - the token is wrong or expired; make a new one in Canvas" if str(e).startswith("401") else ""
        sys.exit(f"Canvas refused the course list ({e}){hint}")
    courses = [c for c in courses if is_current(c, now)]

    written, changed, skipped = set(), [], []
    for course in sorted(courses, key=lambda c: c["name"]):
        try:
            assignments = api(f"courses/{course['id']}/assignments", {"include[]": ["submission"], "order_by": "due_at"})
        except CanvasError as e:
            skipped.append(f'{course["name"]} ({e})')
            continue
        cname = safe_name(course["name"])
        folder = OUT / "Assignments" / safe_name(course.get("course_code") or course["name"], 60)
        names, rows = {}, []
        for a in assignments:
            if not a.get("published", True) or not a.get("name"):
                continue
            base = safe_name(a["name"])
            name = base if base.lower() not in names else f'{base} ({a["id"]})'
            names[name.lower()] = True
            state = assignment_state(a)
            path = folder / f"{name}.md"
            write(path, assignment_note(a, course, cname, state), written, changed)
            rows.append({"a": a, "state": state, "due": parse_time(a.get("due_at")),
                         "path": path.relative_to(VAULT).with_suffix("").as_posix()})
        rows.sort(key=lambda r: (r["due"] is None, r["due"] or now))
        graded = [r for r in rows if r["a"].get("points_possible") or r["due"]]
        done = sum(r["state"]["submitted"] for r in graded)
        write(OUT / "Courses" / f"{cname}.md", course_note(course, rows, done, len(graded)), written, changed)

    # Remove notes this script owns that Canvas no longer has (ended course, deleted assignment).
    removed = []
    if OUT.exists() and not skipped:
        for md in OUT.rglob("*.md"):
            if md.resolve() in written:
                continue
            head = md.read_text(encoding="utf-8", errors="replace")[:400]
            if head.startswith("---") and MARKER in head:
                md.unlink()
                removed.append(md.relative_to(VAULT).as_posix())
        for d in sorted((p for p in OUT.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
            if not any(d.iterdir()):
                d.rmdir()

    print(f"{len(courses)} current course(s): " + ", ".join(c["name"] for c in courses))
    print(f"{len(changed)} note(s) written, {len(removed)} removed")
    for line in changed[:50] + [f"removed {r}" for r in removed[:50]]:
        print("  " + line)
    if skipped:
        print("Skipped (cleanup paused this run): " + "; ".join(skipped))


if __name__ == "__main__":
    main()
