"""Metric 1: monthly arXiv paper counts per query, per category.

Queries are flat (terms joined with AND, no ORs or brackets) after nested
queries got server errors on the first real run (Dec 20, 2026).
"""
import re
import time
import urllib.parse

from common import Partial, http_get, month_bounds

API = "https://export.arxiv.org/api/query"
TOTAL = re.compile(r"<opensearch:totalResults[^>]*>(\d+)</opensearch:totalResults>")


def build(category, terms, month):
    first, last = month_bounds(month)
    parts = [f"cat:{category}"] + list(terms) + [f"submittedDate:[{first:%Y%m%d}0000 TO {last:%Y%m%d}2359]"]
    return " AND ".join(parts)


def count(q):
    url = API + "?" + urllib.parse.urlencode({"search_query": q, "max_results": 0})
    body, _ = http_get(url)
    m = TOTAL.search(body)
    if not m:
        raise RuntimeError(f"No total in arXiv reply for: {q}")
    return int(m.group(1))


def pull(cfg, month_list, existing):
    a = cfg["arxiv"]

    # Test query first: tells "arXiv is down" apart from "our queries are bad".
    try:
        count(build("cs.CL", [], month_list[-2]))
    except Exception as e:
        raise RuntimeError(f"arXiv failed even a simple test query, so arXiv itself looks down: {e}")

    done = {(r["month"], r["category"], r["query_name"]): r for r in existing}
    fresh = set(month_list[-2:])  # newest two months get re-pulled (late submissions)
    rows, failures = [], []
    for name, terms in a["queries"].items():
        for cat in a["categories"]:
            for month in month_list:
                key = (month, cat, name)
                if key in done and month not in fresh:
                    rows.append(done[key])
                    continue
                try:
                    n = count(build(cat, terms, month))
                    rows.append({"month": month, "category": cat, "query_name": name, "count": n})
                except Exception as e:
                    failures.append(f"{name}/{cat}/{month}: {e}")
                    if key in done:
                        rows.append(done[key])  # keep the old value rather than lose it
                time.sleep(a["pause_seconds"])
    if failures:
        raise Partial(rows, f"{len(failures)} arXiv queries failed; first: {failures[0]}")
    return rows
