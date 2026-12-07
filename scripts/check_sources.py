#!/usr/bin/env python3
"""Validate source metadata and check declared HTTP endpoints only."""
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "sources.json"
OUTPUT = ROOT / "status" / "status.json"
VALID_STATUS = {"listed", "needs_review", "archived", "restricted", "broken"}

def load_sources():
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    if not isinstance(sources, list):
        raise ValueError("data/sources.json must be a JSON array")
    ids = set()
    for item in sources:
        for field in ("id", "name", "repository", "category", "kind", "status", "subscription_urls"):
            if field not in item:
                raise ValueError(f"{item.get('id', '<unknown>')}: missing field {field}")
        if item["id"] in ids:
            raise ValueError(f"duplicate source id: {item['id']}")
        ids.add(item["id"])
        if item["status"] not in VALID_STATUS:
            raise ValueError(f"{item['id']}: invalid status {item['status']}")
        if not item["repository"].startswith("https://github.com/"):
            raise ValueError(f"{item['id']}: repository must be a GitHub HTTPS URL")
        if item["status"] == "restricted" and item["subscription_urls"]:
            raise ValueError(f"{item['id']}: restricted sources must not publish subscription URLs")
        for entry in item["subscription_urls"]:
            if not entry.get("url", "").startswith("https://"):
                raise ValueError(f"{item['id']}: subscription URL must use HTTPS")
    return sources

def check_repository_metadata(repository, previous=None):
    match = re.match(r"^https://github\.com/([^/]+)/([^/]+)/?$", repository)
    if not match:
        return {"ok": False, "error": "Invalid GitHub repository URL"}
    owner, name = match.groups()
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "GKD-Subscription-Hub-Metadata/1.0", "X-GitHub-Api-Version": "2022-11-28"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(f"https://api.github.com/repos/{owner}/{name}", headers=headers)
    try:
        with urlopen(request, timeout=18) as response:
            data = json.load(response)
        return {"ok": True, "archived": bool(data.get("archived")), "pushed_at": data.get("pushed_at"), "updated_at": data.get("updated_at"), "created_at": data.get("created_at"), "default_branch": data.get("default_branch"), "stars": data.get("stargazers_count", 0), "forks": data.get("forks_count", 0), "open_issues": data.get("open_issues_count", 0), "checked_at": datetime.now(timezone.utc).isoformat()}
    except HTTPError as error:
        return {"ok": False, "http_status": error.code, "error": str(error), "previous": previous}
    except (URLError, TimeoutError, OSError) as error:
        return {"ok": False, "error": str(error), "previous": previous}

def check(url):
    request = Request(url, headers={"User-Agent": "GKD-Subscription-Hub-LinkChecker/1.1"})
    try:
        with urlopen(request, timeout=18) as response:
            return {"ok": 200 <= response.status < 400, "http_status": response.status,
                    "final_url": response.geturl(),
                    "content_type": response.headers.get("Content-Type", "")}
    except HTTPError as error:
        return {"ok": False, "http_status": error.code, "error": str(error)}
    except (URLError, TimeoutError, OSError) as error:
        return {"ok": False, "error": str(error)}

def check_endpoint_metadata(url, previous=None):
    """Read response headers only; never download or store subscription content."""
    request = Request(url, headers={"User-Agent": "GKD-Subscription-Hub-Header-Monitor/1.0"}, method="HEAD")
    tracked = ("etag", "last_modified", "content_length")
    try:
        with urlopen(request, timeout=18) as response:
            current = {"ok": True, "http_status": response.status,
                       "etag": response.headers.get("ETag"),
                       "last_modified": response.headers.get("Last-Modified"),
                       "content_length": response.headers.get("Content-Length"),
                       "checked_at": datetime.now(timezone.utc).isoformat()}
    except HTTPError as error:
        headers = error.headers or {}
        current = {"ok": False, "http_status": error.code,
                   "etag": headers.get("ETag"), "last_modified": headers.get("Last-Modified"),
                   "content_length": headers.get("Content-Length"), "error": str(error),
                   "checked_at": datetime.now(timezone.utc).isoformat()}
    except (URLError, TimeoutError, OSError) as error:
        return {"ok": False, "available": False, "change_state": "unavailable",
                "error": str(error), "checked_at": datetime.now(timezone.utc).isoformat()}
    if not any(current.get(key) for key in tracked):
        current.update({"available": False, "changed": None, "change_state": "unavailable"})
    elif not previous or not any(previous.get(key) for key in tracked):
        current.update({"available": True, "changed": None, "change_state": "baseline"})
    elif any(current.get(key) and previous.get(key) and current[key] != previous[key] for key in tracked):
        current.update({"available": True, "changed": True, "change_state": "changed"})
    elif any(current.get(key) and previous.get(key) for key in tracked):
        current.update({"available": True, "changed": False, "change_state": "unchanged"})
    else:
        current.update({"available": True, "changed": None, "change_state": "partial"})
    return current

def main():
    sources = load_sources()
    previous = {}
    if OUTPUT.exists():
        try:
            old_data = json.loads(OUTPUT.read_text(encoding="utf-8"))
            for source in old_data.get("results", []):
                for item in source.get("checks", []):
                    previous[(source.get("id"), item.get("url"))] = item
        except (OSError, json.JSONDecodeError):
            previous = {}
    checked_at = datetime.now(timezone.utc).isoformat()
    results = []
    old_by_id = {x.get("id"): x for x in old_data.get("results", [])} if "old_data" in locals() else {}
    for source in sources:
        old_source = old_by_id.get(source["id"], {})
        repo_metadata = check_repository_metadata(source["repository"], old_source.get("repo_metadata"))
        time.sleep(0.15)
        urls = []
        if source["status"] not in {"restricted", "archived"}:
            urls.append({"label": "repository", "type": "repository", "url": source["repository"]})
            urls.extend({"label": item["label"], "type": "subscription", "url": item["url"]}
                        for item in source["subscription_urls"])
        checks = []
        for item in urls:
            current = {**item, **check(item["url"])}
            old = previous.get((source["id"], item["url"]), {})
            if item["type"] == "subscription":
                current["endpoint_metadata"] = check_endpoint_metadata(item["url"], old.get("endpoint_metadata"))
                time.sleep(0.15)
            if current["ok"]:
                current["failure_streak"] = 0
                current["first_failed_at"] = None
                current["last_success_at"] = checked_at
            else:
                current["failure_streak"] = int(old.get("failure_streak", 0)) + 1
                current["first_failed_at"] = old.get("first_failed_at") or checked_at
                current["last_success_at"] = old.get("last_success_at")
            current["checked_at"] = checked_at
            checks.append(current)
            time.sleep(0.15)
        results.append({"id": source["id"], "declared_status": source["status"],
                        "repo_metadata": repo_metadata,
                        "checks": checks,
                        "all_checks_ok": all(item["ok"] for item in checks) if checks else None})
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps({
        "checked_at": checked_at,
        "note": "GitHub repository metadata tracks archive state and maintenance timestamps. Subscription endpoint monitoring uses HEAD response headers only (ETag, Last-Modified, Content-Length); it does not download, parse, or store subscription content. Header changes indicate possible upstream changes, not rule counts or safety. HTTP availability checks do not test rule correctness or compatibility. failure_streak counts consecutive failed checks.",
        "results": results
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Validated {len(sources)} sources; checked {sum(len(x['checks']) for x in results)} URLs.")

if __name__ == "__main__":
    main()
