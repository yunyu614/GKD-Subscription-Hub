#!/usr/bin/env python3
"""Validate source metadata and check declared HTTP endpoints only."""
import json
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

def main():
    sources = load_sources()
    results = []
    for source in sources:
        urls = []
        if source["status"] not in {"restricted", "archived"}:
            urls.append({"label": "repository", "type": "repository", "url": source["repository"]})
            urls.extend({"label": item["label"], "type": "subscription", "url": item["url"]}
                        for item in source["subscription_urls"])
        checks = []
        for item in urls:
            checks.append({**item, **check(item["url"])})
            time.sleep(0.15)
        results.append({"id": source["id"], "declared_status": source["status"],
                        "checks": checks,
                        "all_checks_ok": all(item["ok"] for item in checks) if checks else None})
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps({
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "note": "HTTP availability only; not a rule safety, correctness, or compatibility test.",
        "results": results
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Validated {len(sources)} sources; checked {sum(len(x['checks']) for x in results)} URLs.")

if __name__ == "__main__":
    main()
