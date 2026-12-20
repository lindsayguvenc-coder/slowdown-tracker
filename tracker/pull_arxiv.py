"""Metric 1: monthly arXiv paper counts per query."""
import re
import time
import urllib.parse

from common import http_get, month_bounds

API = "https://export.arxiv.org/api/query"
TOTAL = re.compile(r"<opensearch:totalResults[^>]*>(\d+)</opensearch:totalResults>")


def count(query, month):
    first, last = month_bounds(month)
    q = f"({query}) AND submittedDate:[{first:%Y%m%d}0000 TO {last:%Y%m%d}2359]"
    url = API + "?" + urllib.parse.urlencode({"search_query": q, "max_results": 0})
    body, _ = http_get(url)
    m = TOTAL.search(body)
    if not m:
        raise RuntimeError(f"No total in arXiv reply for {month} / {query[:40]}")
    return int(m.group(1))


def pull(cfg, month_list, existing):
    a = cfg["arxiv"]
    done = {(r["month"], r["query_name"]): r for r in existing}
    rows = []
    # Re-pull the newest two months each time (late submissions); keep older counts as stored.
    fresh = set(month_list[-2:])
    for name, query in a["queries"].items():
        full = query if query.startswith("cat:") else f"{a['category']} AND ({query})"
        for month in month_list:
            key = (month, name)
            if key in done and month not in fresh:
                rows.append(done[key])
                continue
            n = count(full, month)
            rows.append({"month": month, "query_name": name, "count": n})
            time.sleep(a["pause_seconds"])
    return rows
