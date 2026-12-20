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
HISTORY = ROOT / "status" / "history.json"
HISTORY_LIMIT = 500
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
        if item["status"] == "restricted" and not item["repository"]:
            badges = item.get("special_badges") or []
            if "作者禁止传播" not in badges or "仅档案记录" not in badges:
                raise ValueError(f"{item['id']}: restricted archive must carry special badges")
        elif not item["repository"].startswith("https://github.com/"):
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
    """Check endpoint availability with HEAD only; never fall back to GET."""
    request = Request(url, headers={"User-Agent": "GKD-Subscription-Hub-LinkChecker/1.2"}, method="HEAD")
    try:
        with urlopen(request, timeout=18) as response:
            return {"ok": 200 <= response.status < 400, "method": "HEAD",
                    "http_status": response.status, "final_url": response.geturl(),
                    "content_type": response.headers.get("Content-Type", "")}
    except HTTPError as error:
        return {"ok": False, "method": "HEAD", "http_status": error.code,
                "error": str(error), "availability": "unknown" if error.code in {405, 501} else "failed"}
    except (URLError, TimeoutError, OSError) as error:
        return {"ok": False, "method": "HEAD", "availability": "unknown", "error": str(error)}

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
        repo_metadata = check_repository_metadata(source["repository"], old_source.get("repo_metadata")) if source["repository"] else {"ok": False, "error": "restricted archive without repository link"}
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
            elif current.get("availability") == "unknown":
                current["failure_streak"] = int(old.get("failure_streak", 0))
                current["first_failed_at"] = old.get("first_failed_at")
                current["last_success_at"] = old.get("last_success_at")
            else:
                current["failure_streak"] = int(old.get("failure_streak", 0)) + 1
                current["first_failed_at"] = old.get("first_failed_at") or checked_at
                current["last_success_at"] = old.get("last_success_at")
            current["checked_at"] = checked_at
            checks.append(current)
            time.sleep(0.15)
        repository_checks = [item for item in checks if item.get("type") == "repository"]
        subscription_checks = [item for item in checks if item.get("type") == "subscription"]
        results.append({"id": source["id"], "declared_status": source["status"],
                        "repo_metadata": repo_metadata,
                        "checks": checks,
                        "repository_checks_ok": all(item["ok"] for item in repository_checks) if repository_checks else None,
                        "subscription_checks_ok": all(item["ok"] for item in subscription_checks) if subscription_checks else None,
                        "all_checks_ok": all(item["ok"] for item in checks) if checks else None})
    # Append metadata-only change events. Never fetch or store subscription bodies.
    history = {"events": []}
    if HISTORY.exists():
        try:
            history = json.loads(HISTORY.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            history = {"events": []}
    events = list(history.get("events", []))
    for result in results:
        source = next((item for item in sources if item["id"] == result["id"]), {})
        old_source = old_by_id.get(result["id"], {})
        old_repo = old_source.get("repo_metadata") or {}
        new_repo = result.get("repo_metadata") or {}
        if old_repo.get("pushed_at") and new_repo.get("pushed_at") and old_repo["pushed_at"] != new_repo["pushed_at"]:
            events.append({"at": checked_at, "type": "repository_push", "source_id": result["id"],
                           "source_name": source.get("name"), "repository": source.get("repository"),
                           "summary": "上游仓库最近推送时间发生变化",
                           "old": {"pushed_at": old_repo.get("pushed_at")},
                           "new": {"pushed_at": new_repo.get("pushed_at")}})
        if old_repo.get("archived") is not None and new_repo.get("archived") is not None and old_repo.get("archived") != new_repo.get("archived"):
            events.append({"at": checked_at, "type": "repository_archive", "source_id": result["id"],
                           "source_name": source.get("name"), "repository": source.get("repository"),
                           "summary": "GitHub 仓库归档状态发生变化",
                           "old": {"archived": old_repo.get("archived")},
                           "new": {"archived": new_repo.get("archived")}})
        for current in result.get("checks", []):
            if current.get("type") != "subscription":
                continue
            old = previous.get((result["id"], current.get("url")), {})
            old_meta = old.get("endpoint_metadata") or {}
            new_meta = current.get("endpoint_metadata") or {}
            if new_meta.get("change_state") == "changed":
                events.append({"at": checked_at, "type": "endpoint_headers", "source_id": result["id"],
                               "source_name": source.get("name"), "repository": source.get("repository"),
                               "url": current.get("url"), "summary": "订阅线路响应头发生变化（可能有上游更新）",
                               "old": {key: old_meta.get(key) for key in ("etag", "last_modified", "content_length")},
                               "new": {key: new_meta.get(key) for key in ("etag", "last_modified", "content_length")}})
            if old.get("ok") is not None and current.get("ok") is not None and old["ok"] != current["ok"]:
                events.append({"at": checked_at, "type": "endpoint_availability", "source_id": result["id"],
                               "source_name": source.get("name"), "repository": source.get("repository"),
                               "url": current.get("url"), "summary": "订阅线路 HTTP 可用状态发生变化",
                               "old": {"ok": old.get("ok"), "http_status": old.get("http_status")},
                               "new": {"ok": current.get("ok"), "http_status": current.get("http_status")}})
    events.sort(key=lambda item: item.get("at", ""), reverse=True)
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    HISTORY.write_text(json.dumps({
        "generated_at": checked_at,
        "retained_events": min(len(events), HISTORY_LIMIT),
        "note": "仅记录仓库维护元数据、订阅 URL 的 HTTP 状态和 HEAD 响应头变化；不保存订阅规则文件内容。",
        "events": events[:HISTORY_LIMIT]
    }, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps({
        "checked_at": checked_at,
        "note": "GitHub repository metadata tracks archive state and maintenance timestamps. All public URL availability checks use HEAD only and never fall back to GET. Subscription endpoint metadata uses HEAD response headers only (ETag, Last-Modified, Content-Length); it does not download, parse, or store subscription content. HEAD 405/501 and network failures are marked unknown rather than retried with GET. Header changes indicate possible upstream changes, not rule counts or safety. HTTP availability checks do not test rule correctness or compatibility. failure_streak counts consecutive failed checks.",
        "results": results
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Validated {len(sources)} sources; checked {sum(len(x['checks']) for x in results)} URLs.")

if __name__ == "__main__":
    main()
