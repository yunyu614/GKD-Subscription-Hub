#!/usr/bin/env python3
"""HTTP availability checker; does not validate GKD rule behavior."""
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "sources.json"
OUTPUT = ROOT / "status" / "status.json"

def check(url):
    request = Request(url, headers={"User-Agent": "GKD-Subscription-Hub-LinkChecker/1.0"})
    try:
        with urlopen(request, timeout=15) as response:
            return {"ok": 200 <= response.status < 400, "http_status": response.status,
                    "final_url": response.geturl(),
                    "content_type": response.headers.get("Content-Type", "")}
    except HTTPError as error:
        return {"ok": False, "http_status": error.code, "error": str(error)}
    except (URLError, TimeoutError, OSError) as error:
        return {"ok": False, "error": str(error)}

def main():
    sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    results = []
    for source in sources:
        urls = []
        if source.get("status") not in {"restricted", "archived"}:
            urls.append({"label": "repository", "type": "repository", "url": source["repository"]})
            urls.extend({"label": item["label"], "type": "subscription", "url": item["url"]}
                        for item in source.get("subscription_urls", []))
        checks = []
        for item in urls:
            checks.append({**item, **check(item["url"])})
            time.sleep(0.2)
        results.append({"id": source["id"], "declared_status": source["status"],
                        "checks": checks,
                        "all_checks_ok": all(item["ok"] for item in checks) if checks else None})
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps({
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "note": "HTTP availability only; not a rule safety, correctness, or compatibility test.",
        "results": results
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Checked {len(results)} sources.")

if __name__ == "__main__":
    main()
