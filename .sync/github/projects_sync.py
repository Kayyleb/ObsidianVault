#!/usr/bin/env python3
"""Fill project notes with GitHub activity, and create notes for new repos.

For each note directly in Projects/:
  - If it has `repo:` (a GitHub URL or owner/name), fetch that repo.
  - If not, and a repo of yours has the same name (ignoring case, spaces, dashes), add `repo:`.
Then it writes these frontmatter fields (and only these; the rest of the note is untouched):
  gh_url, gh_language, gh_private, gh_pushed, gh_issues, gh_last_commit, gh_activity
gh_activity is commits per week for the last 8 weeks, oldest first.

Repos of yours pushed in the last PROJECTS_NEW_DAYS days that no note points to get a new note
from Templates/Project.md. Forks, archived repos, the vault repo itself and your profile repo
are skipped, as is anything listed in PROJECTS_EXCLUDE.

Environment:
  GH_TOKEN            token for the GitHub API (required)
  GH_PERSONAL         "true" when GH_TOKEN is a personal token that can see your private repos
  PROJECTS_OWNER      your GitHub username (default Kayyleb)
  PROJECTS_EXCLUDE    comma-separated repo names never to create notes for
  PROJECTS_NEW_DAYS   how recent a push must be for a new note (default 30; 0 turns creation off)
  GITHUB_REPOSITORY   set by GitHub Actions: the vault repo, which is skipped
  VAULT_DIR           vault root (default: two folders above this script)
  GITHUB_API          API base (default https://api.github.com)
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

API = os.environ.get("GITHUB_API", "https://api.github.com").rstrip("/")
TOKEN = os.environ.get("GH_TOKEN", "")
PERSONAL = os.environ.get("GH_PERSONAL", "").lower() == "true"
OWNER = os.environ.get("PROJECTS_OWNER") or "Kayyleb"
SELF_REPO = os.environ.get("GITHUB_REPOSITORY", "").lower()
EXCLUDE = {w.strip().lower() for w in os.environ.get("PROJECTS_EXCLUDE", "").split(",") if w.strip()}
NEW_DAYS = int(os.environ.get("PROJECTS_NEW_DAYS") or 30)
VAULT = Path(os.environ.get("VAULT_DIR") or Path(__file__).resolve().parents[2])
PROJECTS = VAULT / "Projects"
WEEKS = 8
GH_KEYS = ("gh_url", "gh_language", "gh_private", "gh_pushed", "gh_issues", "gh_last_commit", "gh_activity")


def gh(path, params=None, pages=1):
    """GET from the GitHub API. Returns None for 404/409 (missing or empty repo)."""
    url = f"{API}/{path.lstrip('/')}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    out = None
    for _ in range(pages):
        req = urllib.request.Request(url, headers={
            "Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "obsidian-projects-sync"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
                link = resp.headers.get("Link", "")
        except urllib.error.HTTPError as e:
            if e.code in (404, 409):
                return out
            raise
        if not isinstance(data, list):
            return data
        out = (out or []) + data
        m = re.search(r'<([^>]+)>;\s*rel="next"', link)
        if not m:
            break
        url = m.group(1)
    return out


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def parse_repo(value):
    v = (value or "").strip().strip("\"'")
    m = re.search(r"github\.com[/:]([^/\s]+)/([^/\s#?]+?)(?:\.git)?/?$", v) or re.fullmatch(r"([\w.-]+)/([\w.-]+)", v)
    return f"{m.group(1)}/{m.group(2)}" if m else None


def split_note(text):
    """(frontmatter lines, body). Frontmatter lines exclude the --- fences."""
    lines = text.split("\n")
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                return lines[1:i], "\n".join(lines[i + 1:])
    return None, text


def fm_get(fm, key):
    for line in fm or []:
        m = re.match(rf"^{re.escape(key)}:\s*(.*)$", line)
        if m:
            return m.group(1).strip()
    return None


def with_fields(text, fields):
    """Return text with these frontmatter keys set; other lines are kept exactly."""
    fm, body = split_note(text)
    if fm is None:
        fm, body = [], text
    keys = set(fields)
    kept, skip_block = [], False
    for line in fm:
        key = re.match(r"^([A-Za-z0-9_-]+):", line)
        if key:
            skip_block = key.group(1) in keys
            if skip_block:
                continue
        elif skip_block and (line.startswith(" ") or line.startswith("\t")):
            continue  # continuation of a replaced key
        else:
            skip_block = False
        kept.append(line)
    for k, v in fields.items():
        kept.append(f"{k}: {v}")
    return "---\n" + "\n".join(kept) + "\n---\n" + body.lstrip("\n")


def repo_fields(full, info):
    now = datetime.now(timezone.utc)
    since = (now - timedelta(weeks=WEEKS)).replace(microsecond=0)
    commits = gh(f"repos/{full}/commits", {"since": since.isoformat().replace("+00:00", "Z"), "per_page": 100}, pages=5) or []
    weeks = [0] * WEEKS
    for c in commits:
        when = datetime.fromisoformat(c["commit"]["committer"]["date"].replace("Z", "+00:00"))
        idx = WEEKS - 1 - int((now - when).total_seconds() // (7 * 86400))
        if 0 <= idx < WEEKS:
            weeks[idx] += 1
    last = commits[0] if commits else ((gh(f"repos/{full}/commits", {"per_page": 1}) or [None])[0])
    message = (last or {}).get("commit", {}).get("message", "").split("\n")[0].strip()
    prs = gh(f"repos/{full}/pulls", {"state": "open", "per_page": 100}, pages=3) or []
    issues = max(0, int(info.get("open_issues_count") or 0) - len(prs))
    return {
        "gh_url": json.dumps(info.get("html_url") or f"https://github.com/{full}"),
        "gh_language": json.dumps(info.get("language") or ""),
        "gh_private": str(bool(info.get("private"))).lower(),
        "gh_pushed": info.get("pushed_at") or "",
        "gh_issues": str(issues),
        "gh_last_commit": json.dumps(message[:90], ensure_ascii=False),
        "gh_activity": "[" + ", ".join(map(str, weeks)) + "]",
    }


def safe_name(s):
    return re.sub(r'[\\/:*?"<>|#^\[\]]', " ", s).strip(" .") or "Untitled"


def main():
    if not TOKEN:
        sys.exit("Set GH_TOKEN.")
    if not PROJECTS.is_dir():
        sys.exit("No Projects folder in the vault.")
    try:
        mine = gh("user/repos", {"affiliation": "owner", "per_page": 100}, pages=5) if PERSONAL \
            else gh(f"users/{OWNER}/repos", {"type": "owner", "per_page": 100}, pages=5)
    except urllib.error.HTTPError as e:
        hint = " - the token is wrong or expired" if e.code == 401 else ""
        sys.exit(f"GitHub refused the repo list ({e.code}){hint}")
    mine = mine or []
    by_full = {r["full_name"].lower(): r for r in mine}
    by_norm = {}
    for r in mine:
        by_norm.setdefault(norm(r["name"]), r)

    notes, linked, changed, missing = [], set(), [], []
    for md in sorted(PROJECTS.glob("*.md")):
        text = md.read_text(encoding="utf-8")
        fm, _ = split_note(text)
        full = parse_repo(fm_get(fm, "repo"))
        add_repo = False
        if not full:
            match = by_norm.get(norm(md.stem))
            if not match:
                continue
            full, add_repo = match["full_name"], True
        notes.append((md, text, full, add_repo))
        linked.add(full.lower())

    # New repos without a note
    created = []
    if NEW_DAYS > 0:
        cutoff = datetime.now(timezone.utc) - timedelta(days=NEW_DAYS)
        template_path = VAULT / "Templates" / "Project.md"
        template = template_path.read_text(encoding="utf-8") if template_path.exists() else "---\ntype: project\nstatus: active\n---\n# {{title}}\n"
        for r in mine:
            full = r["full_name"]
            if (full.lower() in linked or r.get("fork") or r.get("archived") or full.lower() == SELF_REPO
                    or r["name"].lower() == OWNER.lower() or r["name"].lower() in EXCLUDE or not r.get("pushed_at")):
                continue
            if datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")) < cutoff:
                continue
            path = PROJECTS / f"{safe_name(r['name'])}.md"
            if path.exists():
                continue
            text = template.replace("{{title}}", r["name"]).replace("{{date}}", datetime.now().date().isoformat())
            notes.append((path, text, full, True))
            linked.add(full.lower())
            created.append(path.name)

    for path, text, full, add_repo in notes:
        info = by_full.get(full.lower()) or gh(f"repos/{full}")
        if not info:
            missing.append(f"{path.name} -> {full}")
            continue
        fields = repo_fields(full, info)
        if add_repo:
            fields = {"repo": f"https://github.com/{full}", **fields}
        new = with_fields(text, fields)
        if new != text or not path.exists():
            path.write_text(new, encoding="utf-8", newline="\n")
            changed.append(path.name)

    print(f"{len(notes)} project note(s) linked to GitHub; {len(changed)} updated; created: {', '.join(created) or 'none'}")
    for n in changed:
        print("  " + n)
    if missing:
        print("Repo not found or not visible with this token: " + "; ".join(missing))


if __name__ == "__main__":
    main()
