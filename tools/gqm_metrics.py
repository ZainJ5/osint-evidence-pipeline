"""Collect the GQM metrics (docs/milestone3/gqm-report.md) from GitHub and the local clone.

Usage: python tools/gqm_metrics.py > docs/records/m3/gqm-metrics.json
Needs the GitHub CLI (`gh`) logged in with read access to the repository.
"""

import json
import subprocess
import sys
from collections import Counter
from datetime import datetime

REPO = "ZainJ5/osint-evidence-pipeline"


def run(*args: str) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True, encoding="utf-8").stdout


def gh_json(*args: str):
    return json.loads(run("gh", *args))


def gh_pages(path: str, key: str) -> list:
    items = []
    for page in json.loads("[" + run("gh", "api", "--paginate", path).replace("}{", "},{") + "]"):
        items.extend(page[key])
    return items


def days(start: str, end: str) -> float:
    parse = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))  # noqa: E731
    return (parse(end) - parse(start)).total_seconds() / 86400


def defect_metrics() -> dict:
    fields = "number,title,state,labels,createdAt,closedAt"
    issues = gh_json(
        "issue", "list", "-R", REPO, "--state", "all", "--label", "defect", "--limit", "500", "--json", fields
    )

    def label(issue, prefix):
        return next((lb["name"].split(":", 1)[1] for lb in issue["labels"] if lb["name"].startswith(prefix)), "none")

    closed = [i for i in issues if i["state"] == "CLOSED" and i["closedAt"]]
    return {
        "total": len(issues),
        "by_origin": dict(Counter(label(i, "origin:") for i in issues)),
        "by_severity": dict(Counter(label(i, "severity:") for i in issues)),
        "open": sorted(i["number"] for i in issues if i["state"] == "OPEN"),
        "closed": len(closed),
        "mean_days_to_close": round(sum(days(i["createdAt"], i["closedAt"]) for i in closed) / len(closed), 2)
        if closed
        else None,
    }


def merge_parents(sha: str) -> int:
    return len(gh_json("api", f"repos/{REPO}/commits/{sha}")["parents"])


def pull_request_metrics() -> dict:
    fields = "number,author,state,mergedBy,reviews,mergeCommit,headRefName"
    prs = gh_json("pr", "list", "-R", REPO, "--state", "all", "--limit", "500", "--json", fields)
    merged = [p for p in prs if p["state"] == "MERGED"]

    def approved_by_other(pr):
        author = pr["author"]["login"]
        return any(r["state"] == "APPROVED" and r["author"]["login"] != author for r in pr["reviews"])

    return {
        "total": len(prs),
        "merged": len(merged),
        "merged_with_non_author_approval": sum(approved_by_other(p) for p in merged),
        "merged_by_non_author": sum(
            1 for p in merged if p["mergedBy"] and p["mergedBy"]["login"] != p["author"]["login"]
        ),
        "merged_as_merge_commit": sum(
            1 for p in merged if p["mergeCommit"] and merge_parents(p["mergeCommit"]["oid"]) == 2
        ),
        "per_author": dict(Counter(p["author"]["login"] for p in prs)),
    }


def ci_metrics() -> dict:
    runs = gh_pages(f"repos/{REPO}/actions/runs?per_page=100", "workflow_runs")
    done = [r for r in runs if r["status"] == "completed"]
    on_main = [r for r in done if r["head_branch"] == "main" and r["event"] == "push"]

    def rate(rs):
        return round(sum(r["conclusion"] == "success" for r in rs) / len(rs), 3) if rs else None

    return {
        "completed_runs": len(done),
        "success_rate": rate(done),
        "by_conclusion": dict(Counter(r["conclusion"] for r in done)),
        "main_push_runs": len(on_main),
        "main_push_success_rate": rate(on_main),
    }


def tdd_order_metrics() -> dict:
    """For each M3 pull request: does its first commit change only files under tests/ (a failing test first)?"""
    prs = gh_json("pr", "list", "-R", REPO, "--state", "all", "--limit", "500", "--json", "number,headRefName")
    result = {}
    for pr in sorted(prs, key=lambda p: p["number"]):
        if not pr["headRefName"].startswith(("feature/m3-", "fix/m3-")):
            continue
        commits = gh_json("pr", "view", str(pr["number"]), "-R", REPO, "--json", "commits")["commits"]
        own = [c for c in commits if len(c.get("parents", [])) < 2 and not c["messageHeadline"].startswith("Merge ")]
        if not own:
            continue
        files = gh_json("api", f"repos/{REPO}/commits/{own[0]['oid']}")["files"]
        result[f"#{pr['number']} {pr['headRefName']}"] = {
            "first_commit": own[0]["messageHeadline"],
            "tests_only": all(f["filename"].startswith("tests/") for f in files),
        }
    return result


def main() -> None:
    data = {
        "collected_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "defects": defect_metrics(),
        "pull_requests": pull_request_metrics(),
        "ci": ci_metrics(),
        "m3_branches_test_first": tdd_order_metrics(),
    }
    json.dump(data, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
