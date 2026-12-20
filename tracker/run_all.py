"""Monthly run. Each source runs on its own, so one failure doesn't stop the others.

Usage: python3 tracker/run_all.py [--force]
Without --force, a run that finds this month already done exits quietly (that's
the 8th-of-the-month contingency run doing nothing because the 1st worked).
"""
import datetime as dt
import sys
import traceback

from common import freeze_baseline_if_due, load_config, months, read_csv, write_csv, write_json
import pull_arxiv
import pull_github
import pull_hf

SOURCES = [
    ("arxiv", "arxiv.csv", ["month", "query_name", "count"], pull_arxiv.pull),
    ("hf", "hf_models.csv",
     ["model_id", "org", "country", "created_month", "params", "size_bucket", "kind"], pull_hf.pull),
    ("github", "github.csv", ["month", "repo", "commits", "new_issues"], pull_github.pull),
]


def log(msg):
    print(msg, flush=True)


def main():
    force = "--force" in sys.argv
    cfg = load_config()
    this_month = dt.date.today().strftime("%Y-%m")
    last = (read_csv("run_history.csv") or [{}])[-1]
    if not force and last.get("month") == this_month and last.get("status") == "ok":
        log(f"{this_month} already pulled OK. Nothing to do.")
        return 0

    freeze_baseline_if_due(cfg, log)
    month_list = months(cfg["months_back"])
    status = {}
    for name, fn, fields, pull in SOURCES:
        log(f"Pulling {name}...")
        try:
            rows = pull(cfg, month_list, read_csv(fn))
            write_csv(fn, fields, rows)
            status[name] = {"ok": True, "rows": len(rows)}
            log(f"  {name}: {len(rows)} rows")
        except Exception as e:  # keep going; report at the end
            status[name] = {"ok": False, "error": f"{type(e).__name__}: {e}"}
            log(f"  {name} FAILED:\n{traceback.format_exc()}")

    all_ok = all(s["ok"] for s in status.values())
    now = dt.datetime.utcnow().isoformat(timespec="seconds") + "Z"
    write_json("last_run.json", {"ran_at": now, "month": this_month, "all_ok": all_ok, "sources": status})
    history = read_csv("run_history.csv")
    history.append({"ran_at": now, "month": this_month, "status": "ok" if all_ok else "partial",
                    "failed": " ".join(k for k, s in status.items() if not s["ok"])})
    write_csv("run_history.csv", ["ran_at", "month", "status", "failed"], history)
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
