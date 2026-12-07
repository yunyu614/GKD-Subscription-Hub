#!/usr/bin/env python3
"""Discover GKD subscription repositories as review-only candidates.

This script never edits data/sources.json and never publishes subscription URLs.
"""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "sources.json"
OUTPUT = ROOT / "status" / "candidates.json"
API = "https://api.github.com/search/repositories?q=topic:gkd-subscription&sort=updated&order=desc&per_page=100"


def main():
    known = set()
    for item in json.loads(SOURCES.read_text(encoding="utf-8")):
        known.add(item["repository"].rstrip("/").lower())

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GKD-Subscription-Hub-Discovery",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(API, headers=headers)
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)

    candidates = []
    for repo in payload.get("items", []):
        url = repo.get("html_url", "").rstrip("/")
        if not url or url.lower() in known or repo.get("archived"):
            continue
        candidates.append({
            "full_name": repo.get("full_name"),
            "repository": url,
            "description": repo.get("description") or "",
            "stars": repo.get("stargazers_count", 0),
            "forks": repo.get("forks_count", 0),
            "pushed_at": repo.get("pushed_at"),
            "updated_at": repo.get("updated_at"),
            "language": repo.get("language"),
            "topics": repo.get("topics", []),
            "default_branch": repo.get("default_branch"),
            "review_status": "needs_review",
            "review_note": "仅为 GitHub topic 搜索候选；需人工核对 README、订阅地址、许可证和传播限制。",
        })

    candidates.sort(key=lambda x: (x["pushed_at"] or "", x["stars"]), reverse=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps({
        "discovered_at": datetime.now(timezone.utc).isoformat(),
        "source": API,
        "total_candidates": len(candidates),
        "note": "候选清单，不代表已审核或推荐；不会自动写入 data/sources.json。",
        "candidates": candidates,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Found {len(candidates)} review-only candidates.")


if __name__ == "__main__":
    main()
