"""Keep each published post's observed revision days across syncs."""
import argparse
import json
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE = "_data/notion_sync_state.json"
HISTORY = ROOT / "_data/post_activity.json"
KST = timezone(timedelta(hours=9))


def local_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(KST)


def record(days, created, key, edited):
    if not edited or key not in created:
        return
    changed = local_time(edited)
    # Match post-time.html, which displays edit times to the minute.
    if int(changed.timestamp()) // 60 > int(created[key].timestamp()) // 60:
        days.setdefault(key, set()).add(changed.date().isoformat())


def backfill(days, created):
    # One-time bootstrap from the full checkout, never needed by the runner.
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True)

    for rev in git("rev-list", "HEAD", "--", STATE).splitlines():
        pages = json.loads(git("show", f"{rev}:{STATE}"))["pages"]
        for key, page in pages.items():
            record(days, created, key.replace("-", ""), page.get("last_edited_time"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backfill", action="store_true", help="Recover older Notion edit days from Git")
    args = parser.parse_args()
    previous = json.loads(HISTORY.read_text()) if HISTORY.exists() else {}
    pages = json.loads((ROOT / STATE).read_text())["pages"]
    days, created = {}, {}
    for path in (ROOT / "_posts").glob("*.md"):
        header = path.read_text(encoding="utf-8").split("\n---", 1)[0]
        fields = dict(re.findall(r"^(notion_id|coding_test_id|date|last_modified_at):[ \t]*(.+)$", header, re.M))
        key = fields.get("notion_id", "").replace("-", "") or fields.get("coding_test_id", "").strip('"')
        if not key:
            continue
        created[key] = local_time(fields["date"])
        days[key] = set(previous.get(key, []))
        edited = pages.get(key, {}).get("last_edited_time") or fields.get("last_modified_at")
        record(days, created, key, edited)

    if args.backfill:
        backfill(days, created)
    history = {key: sorted(values) for key, values in days.items() if values}
    HISTORY.write_text(json.dumps(history, sort_keys=True, indent=2) + "\n")
    print(f"Activity: {len(created)} posts, {sum(map(len, history.values()))} post revision days.")


if __name__ == "__main__":
    main()
