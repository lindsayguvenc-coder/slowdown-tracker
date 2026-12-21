"""Daily: has the next Opus come out? (decision D12)

Reads Anthropic's public models page (no key, no AI), pulls out every Opus name on it, and compares them with the
names already known in config.json -> opus_watch.known. A new one sends a Pushover push that links the Parking Lot
row, and keeps sending one a day until block_start is set in config.json (step 1 of that row), so it can't be
forgotten. If the page can't be read, or shows no Opus names at all (its layout changed), three days running, it
pushes that too, so the watcher never goes quiet.

Usage: python3 tracker/opus_watch.py            (real run)
       python3 tracker/opus_watch.py --dry-run  (no push, prints what it would send)
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request

from common import http_get, load_config, read_json, write_json

STATE = "opus_watch.json"
NAMES = [
    re.compile(r"\bclaude-opus-(\d+(?:-\d+)*)\b"),      # API IDs: claude-opus-5-5
    re.compile(r"/models/opus-(\d+(?:-\d+)*)/"),         # model page links: /models/opus-5-5/
]


def opus_names(text):
    found = set()
    for pat in NAMES:
        for m in pat.finditer(text):
            parts = m.group(1).split("-")
            # Drop a trailing date snapshot (claude-opus-4-1-20250805): 8 digits isn't a version number.
            parts = [p for p in parts if len(p) < 8]
            if parts:
                found.add("opus-" + "-".join(parts))
    return found


def push(title, message, url, dry):
    if dry:
        print(f"[dry run] would push: {title} | {message} | {url}")
        return
    token, user = os.environ.get("PUSHOVER_APP_TOKEN"), os.environ.get("PUSHOVER_USER_KEY")
    if not token or not user:
        raise RuntimeError("Pushover secrets are not set, so the push could not be sent.")
    data = urllib.parse.urlencode({"token": token, "user": user, "title": title, "message": message,
                                   "url": url, "url_title": "Open the Parking Lot row", "priority": 1}).encode()
    with urllib.request.urlopen(urllib.request.Request("https://api.pushover.net/1/messages.json", data=data),
                                timeout=60) as r:
        if r.status != 200:
            raise RuntimeError(f"Pushover answered HTTP {r.status}")


def main(argv):
    dry = "--dry-run" in argv
    cfg = load_config()
    w = cfg["opus_watch"]
    state = read_json(STATE) or {"failures_in_a_row": 0, "new_seen": {}}
    today = dt.date.today().isoformat()

    try:
        body, _ = http_get(w["page"])
        names = opus_names(body)
        if not names:
            raise RuntimeError("the page showed no Opus names at all (its layout may have changed)")
    except Exception as e:
        state["failures_in_a_row"] = state.get("failures_in_a_row", 0) + 1
        state["last_failure"] = f"{today}: {e}"
        print(f"Couldn't read the models page ({state['failures_in_a_row']} in a row): {e}")
        if state["failures_in_a_row"] >= 3:
            push("Opus watcher can't read the models page",
                 f"{state['failures_in_a_row']} days in a row. It won't notice a new Opus until this is looked at. {e}",
                 w["row_link"], dry)
        if not dry:
            write_json(STATE, state)
        return 0  # handled: counted, and pushed at 3. A crash (exit 1) is what the workflow's own alarm is for.

    state["failures_in_a_row"] = 0
    known = set(w["known"])
    new = sorted(names - known)
    for n in new:
        state["new_seen"].setdefault(n, today)
    print(f"Opus names on the page: {sorted(names)}. New: {new or 'none'}.")

    if new and not cfg.get("block_start"):
        first = min(state["new_seen"][n] for n in new)
        push("A new Opus is out: lock the tracker's before",
             f"New on Anthropic's models page: {', '.join(new)} (first seen {first}). Step 1: set block_start "
             "in slowdown-tracker. This push repeats daily until it's set.",
             w["row_link"], dry)
    if not dry:
        write_json(STATE, state)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
