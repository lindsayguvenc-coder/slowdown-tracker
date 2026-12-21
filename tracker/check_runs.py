"""The two jobs watch each other (decision D12), so neither can stop without a push.

Usage: python3 tracker/check_runs.py <workflow file> <max age in days>
Pushes through Pushover if that workflow has no successful run newer than the max age.
"""
import datetime as dt
import json
import os
import sys

from common import http_get
from opus_watch import push

ROW = "https://github.com/lindsayguvenc-coder/slowdown-tracker/actions"


def main(argv):
    workflow, max_days = argv[0], int(argv[1])
    repo = os.environ["GITHUB_REPOSITORY"]
    h = {"Accept": "application/vnd.github+json", "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
    body, _ = http_get(f"https://api.github.com/repos/{repo}/actions/workflows/{workflow}/runs?status=success&per_page=1", h)
    runs = json.loads(body).get("workflow_runs", [])
    now = dt.datetime.now(dt.timezone.utc)
    if runs:
        last = dt.datetime.fromisoformat(runs[0]["created_at"].replace("Z", "+00:00"))
        age = (now - last).days
        print(f"{workflow}: last good run {last:%Y-%m-%d}, {age} days ago (limit {max_days}).")
        if age <= max_days:
            return 0
        msg = f"No good run of {workflow} in {age} days (limit {max_days})."
    else:
        msg = f"{workflow} has never had a good run."
    push("slowdown-tracker: a job has gone quiet", msg, f"https://github.com/{repo}/actions/workflows/{workflow}", False)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
