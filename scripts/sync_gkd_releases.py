#!/usr/bin/env python3
"""Sync official GKD GitHub Releases into a static manifest for the site."""
from __future__ import annotations
import json, os, sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

API = "https://api.github.com/repos/gkd-kit/gkd/releases?per_page=100&page={}"
OUT = Path("data/gkd-releases.json")

def fetch(page: int) -> list[dict]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "GKD-Subscription-Hub"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(API.format(page), headers=headers)
    with urlopen(req, timeout=30) as response:
        payload = json.load(response)
    if not isinstance(payload, list):
        raise ValueError("GitHub Releases API returned a non-list payload")
    return payload

def arch(name: str) -> str:
    n = name.lower()
    if "universal" in n or "universal" in n.replace("_", "-"):
        return "通用"
    if "arm64" in n or "arm64-v8a" in n:
        return "ARM64"
    if "armeabi" in n or "armv7" in n:
        return "ARMv7"
    if "x86_64" in n or "x64" in n:
        return "x86_64"
    if "x86" in n:
        return "x86"
    return "未区分架构"

def main() -> None:
    releases: list[dict] = []
    for page in range(1, 11):
        batch = fetch(page)
        if not batch:
            break
        for rel in batch:
            assets = []
            for asset in rel.get("assets", []):
                name = asset.get("name", "")
                if not name.lower().endswith(".apk"):
                    continue
                assets.append({
                    "name": name,
                    "architecture": arch(name),
                    "size": asset.get("size"),
                    "content_type": asset.get("content_type"),
                    "download_url": asset.get("browser_download_url"),
                    "digest": asset.get("digest"),
                })
            releases.append({
                "tag": rel.get("tag_name"),
                "name": rel.get("name") or rel.get("tag_name"),
                "published_at": rel.get("published_at"),
                "prerelease": bool(rel.get("prerelease")),
                "draft": bool(rel.get("draft")),
                "html_url": rel.get("html_url"),
                "body": rel.get("body") or "",
                "assets": assets,
            })
        if len(batch) < 100:
            break
    if not releases:
        raise RuntimeError("No releases received; refusing to overwrite existing manifest")
    stable = [r for r in releases if not r["prerelease"] and not r["draft"]]
    if not stable:
        raise RuntimeError("No stable release received; refusing to overwrite existing manifest")
    manifest = {
        "schema": "gkd-release-index.v1",
        "source": "https://api.github.com/repos/gkd-kit/gkd/releases",
        "repository": "https://github.com/gkd-kit/gkd",
        "synced_at": datetime.now(timezone.utc).isoformat(),
        "latest_stable_tag": stable[0]["tag"],
        "releases": releases,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    temp = OUT.with_suffix(".json.tmp")
    temp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(OUT)
    print(f"Synced {len(releases)} releases; latest stable: {stable[0]['tag']}")

if __name__ == "__main__":
    main()
