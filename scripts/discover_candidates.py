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

# Repositories with explicit no-redistribution/no-public-display terms, or
# aggregations known to contain rules from restricted upstreams. Keep these
# out of the public candidate index; do not expose their links here.
# This is a conservative metadata filter, not a legal determination.
POLICY_EXCLUSIONS = {
    "mrlctate/gkd-mrlc",
    "xiake910/gdk-rules",
    "nisconder/nisconder-gkd-subscription",
    "dlzbm/gkd-merged-subscription",
    "aoguai/subscription",
    "aliuscode/gkd-subscription",
    "cjy0812/ling033_gkd_rules",
    "dear-ded/gkd-subscription",
}

# Known repositories that still carry the upstream subscription-template README
# and have not published a clear, author-maintained import entry.
TEMPLATE_FORKS = {
    "breathe0503/gkd_subscription",
    "wongchao-ig/subscription",
    "panglw/gkd",
    "devlmeikrai/gkd-subscription",
    "qing-xiao/subscription-template",
    "acgzoom/subscription-template",
    "0123z/gkd-subscription",
    "ywt1539/gkd-subscription",
}
MANUAL_REVIEW_NOTES = {
    "kkyoung2025/kkyoung": "仓库仍使用 GKD 官方模板 README，未找到作者明确给出的订阅导入说明或许可证；虽有自定义构建产物，仍需作者说明后再考虑收录。",
}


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
    excluded_count = 0
    for repo in payload.get("items", []):
        url = repo.get("html_url", "").rstrip("/")
        if not url or url.lower() in known or repo.get("archived"):
            continue
        full_name = (repo.get("full_name") or "").lower()
        if full_name in POLICY_EXCLUSIONS:
            excluded_count += 1
            continue
        description = repo.get("description") or ""
        topics = repo.get("topics", [])
        haystack = (repo.get("name", "") + " " + description + " " + " ".join(topics)).lower()
        name_and_description = (repo.get("name", "") + " " + description).lower()
        has_gkd_context = "gkd" in name_and_description or "gkd" in topics or "gkd-rules" in topics
        has_subscription_signal = any(term in name_and_description for term in ("订阅", "规则", "subscription", "rule"))
        tool_terms = ("工具", "tool", "template", "模板", "editor", "辅助", "lab")
        if full_name in TEMPLATE_FORKS:
            relevance = "tool_or_template"
            relevance_note = "已人工抽查：README 仍为 GKD 官方 subscription-template 模板说明，未提供明确的作者订阅导入入口；暂不视为可用订阅源。"
        elif has_gkd_context and has_subscription_signal and any(term in name_and_description for term in ("订阅", "规则", "subscription", "rule")):
            relevance = "likely_subscription"
            relevance_note = "仓库名称或描述明确涉及 GKD 与订阅/规则；仍需人工核验 README、文件和授权。"
        elif has_gkd_context and any(term in haystack for term in tool_terms):
            relevance = "tool_or_template"
            relevance_note = "更像 GKD 工具、模板或辅助项目，不应直接当作可导入订阅。"
        else:
            relevance = "unclear"
            relevance_note = "仅凭仓库元数据无法确认是否为 GKD 可导入订阅；可能是误标 Topic。"
        review_note = "仅为 GitHub topic 搜索候选；需人工核对 README、订阅地址、许可证和传播限制。"
        if full_name == "lancy69/gkd-subscription":
            review_note += " 该仓库公开订阅文件 id=0，可能与 GKD 内置默认订阅冲突；待确认前不建议导入。"
        if full_name in MANUAL_REVIEW_NOTES:
            review_note += " " + MANUAL_REVIEW_NOTES[full_name]
        candidates.append({
            "full_name": repo.get("full_name"),
            "repository": url,
            "description": description,
            "stars": repo.get("stargazers_count", 0),
            "forks": repo.get("forks_count", 0),
            "pushed_at": repo.get("pushed_at"),
            "updated_at": repo.get("updated_at"),
            "language": repo.get("language"),
            "topics": topics,
            "default_branch": repo.get("default_branch"),
            "review_status": "needs_review",
            "relevance": relevance,
            "relevance_note": relevance_note,
            "review_note": review_note,
        })

    candidates.sort(key=lambda x: (x["pushed_at"] or "", x["stars"]), reverse=True)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps({
        "discovered_at": datetime.now(timezone.utc).isoformat(),
        "source": API,
        "total_candidates": len(candidates),
        "excluded_by_policy": excluded_count,
        "note": "候选清单不代表已审核或推荐；明确禁止公开展示/传播或含受限上游来源的项目会被过滤，不会自动写入 data/sources.json。",
        "candidates": candidates,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Found {len(candidates)} review-only candidates.")


if __name__ == "__main__":
    main()
