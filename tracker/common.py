"""Shared helpers. Standard library only, so the GitHub job needs no installs."""
import csv
import datetime as dt
import json
import os
import shutil
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
BASELINE = os.path.join(DATA, "baseline")
USER_AGENT = "slowdown-tracker (github.com/lindsayguvenc-coder/slowdown-tracker)"


class Partial(Exception):
    """Some of a source's pulls failed; `rows` holds what did work, so it still gets saved."""

    def __init__(self, rows, message):
        super().__init__(message)
        self.rows = rows


def load_config():
    with open(os.path.join(ROOT, "tracker", "config.json")) as f:
        return json.load(f)


def months(back, today=None):
    """Last `back` complete calendar months plus the current one, oldest first, as 'YYYY-MM'."""
    today = today or dt.date.today()
    y, m = today.year, today.month
    out = []
    for _ in range(back + 1):
        out.append(f"{y:04d}-{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return list(reversed(out))


def month_bounds(month):
    """('YYYY-MM') -> (first day, last day) as dates."""
    y, m = map(int, month.split("-"))
    first = dt.date(y, m, 1)
    nxt = dt.date(y + (m == 12), 1 if m == 12 else m + 1, 1)
    return first, nxt - dt.timedelta(days=1)


def _guard(path):
    """Hard stop: nothing may write inside the frozen baseline (CLAUDE.md rule 1)."""
    real = os.path.realpath(path)
    if real == os.path.realpath(BASELINE) or real.startswith(os.path.realpath(BASELINE) + os.sep):
        raise PermissionError(f"Refusing to write inside the frozen baseline: {path}")


def write_csv(name, fieldnames, rows):
    path = os.path.join(DATA, name)
    _guard(path)
    os.makedirs(DATA, exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    os.replace(tmp, path)  # all-or-nothing, so a crash never leaves half a file


def read_csv(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def read_json(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return None
    with open(path) as f:
        return json.load(f)


def write_json(name, obj):
    path = os.path.join(DATA, name)
    _guard(path)
    os.makedirs(DATA, exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write("\n")


def freeze_baseline_if_due(cfg, log):
    """Copy live CSVs into data/baseline/ once, on the first run after block_start is set."""
    if not cfg.get("block_start") or os.path.exists(BASELINE):
        return False
    os.makedirs(BASELINE)
    for fn in sorted(os.listdir(DATA)):
        if fn.endswith(".csv"):
            shutil.copy2(os.path.join(DATA, fn), os.path.join(BASELINE, fn))
    with open(os.path.join(BASELINE, "FROZEN.txt"), "w") as f:
        f.write(f"Frozen {dt.datetime.utcnow().isoformat()}Z. block_start={cfg['block_start']}. Never edit.\n")
    log(f"Baseline frozen into data/baseline/ (block_start {cfg['block_start']}).")
    return True


def http_get(url, headers=None, tries=4):
    """GET with retries and backoff. Returns (body_text, response_headers)."""
    h = {"User-Agent": USER_AGENT}
    h.update(headers or {})
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers=h)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8"), dict(r.headers)
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 429:
                # Rate-limited: honor Retry-After if given, else wait a full minute or more.
                try:
                    wait = int(e.headers.get("Retry-After", "0"))
                except (TypeError, ValueError):
                    wait = 0
                time.sleep(max(wait, 60 * (attempt + 1)))
                continue
            if e.code in (403, 500, 502, 503, 504):
                time.sleep(10 * (attempt + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as e:
            last = e
            time.sleep(10 * (attempt + 1))
    raise RuntimeError(f"Gave up on {url}: {last}")
