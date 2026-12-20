"""Metric 4: commits and new issues per month for open pretraining repos."""
import json
import os
import re
import time
import urllib.parse

from common import http_get, month_bounds

API = "https://api.github.com"


def _headers():
    h = {"Accept": "application/vnd.github+json"}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        h["Authorization"] = f"Bearer {tok}"
    return h


def commits(repo, month):
    first, last = month_bounds(month)
    q = urllib.parse.urlencode({"since": f"{first}T00:00:00Z", "until": f"{last}T23:59:59Z", "per_page": 1})
    body, headers = http_get(f"{API}/repos/{repo}/commits?{q}", _headers())
    link = headers.get("Link") or headers.get("link") or ""
    for part in link.split(","):
        if 'rel="last"' in part:
            url = part.split(";")[0].strip(" <>")
            page = urllib.parse.parse_qs(urllib.parse.urlparse(url).query).get("page")
            if page:
                return int(page[0])  # per_page=1, so the last page number is the count
    return len(json.loads(body))


def new_issues(repo, month, pause):
    first, last = month_bounds(month)
    q = f"repo:{repo} type:issue created:{first}..{last}"
    body, _ = http_get(f"{API}/search/issues?" + urllib.parse.urlencode({"q": q, "per_page": 1}), _headers())
    time.sleep(pause)  # search API allows about 30 calls a minute
    return json.loads(body)["total_count"]


def pull(cfg, month_list, existing):
    g = cfg["github"]
    done = {(r["month"], r["repo"]): r for r in existing}
    fresh = set(month_list[-2:])
    rows = []
    for repo in g["repos"]:
        for month in month_list:
            key = (month, repo)
            if key in done and month not in fresh:
                rows.append(done[key])
                continue
            rows.append({
                "month": month, "repo": repo,
                "commits": commits(repo, month),
                "new_issues": new_issues(repo, month, g["search_pause_seconds"]),
            })
    return rows
