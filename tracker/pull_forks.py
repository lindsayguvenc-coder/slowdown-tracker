"""Metric 4b: new forks per month of small-scale pretraining repos (the hobbyist signal).

A fork is usually someone starting their own small training project. GitHub
only lists forks that still exist, so past months can shrink slightly over
time (deleted forks drop out). The frozen baseline keeps the "before" as it
was seen.
"""
import collections
import json
import os
import urllib.parse

from common import http_get

API = "https://api.github.com"


def _headers():
    h = {"Accept": "application/vnd.github+json"}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        h["Authorization"] = f"Bearer {tok}"
    return h


def fork_months(repo, earliest):
    """Count forks per creation month. GitHub lists them newest first, so stop once a page is older than the window."""
    counts = collections.Counter()
    page = 1
    while True:
        q = urllib.parse.urlencode({"sort": "newest", "per_page": 100, "page": page})
        body, _ = http_get(f"{API}/repos/{repo}/forks?{q}", _headers())
        batch = json.loads(body)
        if not batch:
            break
        for f in batch:
            counts[f["created_at"][:7]] += 1
        if batch[-1]["created_at"][:7] < earliest:
            break  # sorted newest first, so everything after this is older than the window
        page += 1
    return counts


def pull(cfg, month_list, existing):
    rows = []
    for repo in cfg["github"]["fork_repos"]:
        counts = fork_months(repo, month_list[0])
        for month in month_list:
            rows.append({"month": month, "repo": repo, "new_forks": counts.get(month, 0)})
    return rows
