"""Metrics 2 and 3: every model from the listed Hugging Face orgs, with month, size, and original-vs-derived."""
import json
import re
import urllib.parse

from common import http_get

API = "https://huggingface.co/api/models"
SIZE_IN_NAME = re.compile(r"(\d+(?:\.\d+)?)\s*([BbMm])(?![a-zA-Z])")


def bucket(params):
    if params is None:
        return "unknown"
    if params < 1e9:
        return "under_1B"
    if params < 10e9:
        return "1B_10B"
    if params < 100e9:
        return "10B_100B"
    return "over_100B"


def params_of(m):
    st = m.get("safetensors") or {}
    if st.get("total"):
        return int(st["total"])
    hit = SIZE_IN_NAME.search(m.get("id", "").split("/")[-1])
    if hit:
        n, unit = float(hit.group(1)), hit.group(2).upper()
        return int(n * (1e9 if unit == "B" else 1e6))
    return None


def list_org(org):
    q = urllib.parse.urlencode(
        [("author", org), ("limit", 1000), ("full", "false")]
        + [("expand[]", k) for k in ("createdAt", "safetensors", "tags", "pipeline_tag")]
    )
    out, url = [], f"{API}?{q}"
    while url:
        body, headers = http_get(url)
        out.extend(json.loads(body))
        link = headers.get("Link") or headers.get("link") or ""
        nxt = re.search(r'<([^>]+)>;\s*rel="next"', link)
        url = nxt.group(1) if nxt else None
    return out


def pull(cfg, month_list, existing):
    h = cfg["hf"]
    keep = set(h["pipeline_tags"])
    rows = []
    for org, country in h["orgs"].items():
        for m in list_org(org):
            if m.get("pipeline_tag") not in keep:
                continue
            created = (m.get("createdAt") or "")[:7]
            tags = m.get("tags") or []
            derived = any(t.startswith("base_model:") for t in tags)
            p = params_of(m)
            rows.append({
                "model_id": m["id"], "org": org, "country": country,
                "created_month": created, "params": p if p is not None else "",
                "size_bucket": bucket(p), "kind": "derived" if derived else "original",
            })
    rows.sort(key=lambda r: (r["created_month"], r["model_id"]))
    return rows
