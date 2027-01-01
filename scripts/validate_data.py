#!/usr/bin/env python3
"""Validate GKD Subscription Hub's public index without fetching upstream rule files."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
VALID_SOURCE_STATUS = {"listed", "needs_review", "archived", "restricted", "broken"}
HIDDEN_PUBLICATION_EXCLUSIONS = {
    "shichunlai/gkd-rules", "aoguai/subscription",
    "cjy0812/ling033_gkd_rules", "yanmuq/muqi_gkd",
    "aisouler/gkd_subscription", "lin-arm/gkd-rules",
    "mrlctate/gkd-mrlc", "emptylight370/gkd-subscription",
    "youshu2008/gkd-subscription", "wait1258/gkd-rules",
}
REPO_RE = re.compile(r"^https://github\.com/[^/]+/[^/]+/?$", re.I)
# Catalog cards filter on a small set of groups instead of free-form category names.
CATEGORY_GROUPS = {"综合订阅", "个人订阅", "专项订阅", "补充规则", "整合订阅", "目录与历史", "其他"}


def is_public_https_url(value):
    """Accept only absolute HTTPS links without embedded credentials."""
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = urlparse(value.strip())
        return parsed.scheme.lower() == "https" and bool(parsed.hostname) and not parsed.username and not parsed.password
    except ValueError:
        return False


def read_json(path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def validate():
    errors, warnings = [], []
    sources = read_json(ROOT / "data/sources.json", [])
    status = read_json(ROOT / "status/status.json", {})
    candidates_doc = read_json(ROOT / "status/candidates.json", {})
    history = read_json(ROOT / "status/history.json", {})
    if not isinstance(sources, list):
        return ["data/sources.json must be an array"], warnings

    ids, repos = set(), set()
    subscription_ids = {}
    for index, source in enumerate(sources):
        prefix = f"data/sources.json[{index}]"
        if not isinstance(source, dict):
            errors.append(f"{prefix}: record must be an object")
            continue
        for field in ("id", "name", "repository", "category", "kind", "status", "subscription_urls"):
            if field not in source:
                errors.append(f"{prefix}: missing {field}")
        summary = source.get("summary")
        if not isinstance(summary, str) or not 1 <= len(summary.strip()) <= 60:
            errors.append(f"{prefix}: summary must be a string of 1-60 characters")
        if source.get("category_group") not in CATEGORY_GROUPS:
            errors.append(f"{prefix}: category_group must be one of {sorted(CATEGORY_GROUPS)}")
        sid = source.get("id")
        if sid in ids:
            errors.append(f"{prefix}: duplicate id {sid}")
        ids.add(sid)
        repo = str(source.get("repository", "")).rstrip("/").lower()
        if source.get("status") == "restricted" and not repo:
            # Author-prohibited archive entries carry no repository link.
            pass
        elif not REPO_RE.match(str(source.get("repository", ""))):
            errors.append(f"{prefix}: repository must be a canonical GitHub HTTPS URL")
        if repo:
            if repo in repos:
                errors.append(f"{prefix}: duplicate repository {repo}")
            repos.add(repo)
        if source.get("status") == "restricted":
            badges = source.get("special_badges") or []
            if "作者禁止传播" not in badges or "仅档案记录" not in badges:
                errors.append(f"{prefix}: restricted archive must carry 作者禁止传播/仅档案记录 badges")
            if source.get("author_statement_url") or source.get("license_url"):
                errors.append(f"{prefix}: restricted archive must not publish direct links")
            if source.get("repository"):
                errors.append(f"{prefix}: restricted archive must not publish a repository link")
        if source.get("status") not in VALID_SOURCE_STATUS:
            errors.append(f"{prefix}: invalid status {source.get('status')}")
        if source.get("status") == "listed":
            if source.get("verification_status") != "verified":
                errors.append(f"{prefix}: listed source must be marked verified")
            if source.get("recommendation_status") not in {"recommended", "caution"}:
                errors.append(f"{prefix}: listed source needs recommendation_status recommended or caution")
        subscription_id = source.get("subscription_id")
        if subscription_id is not None:
            if not isinstance(subscription_id, int) or subscription_id <= 0:
                errors.append(f"{prefix}: subscription_id must be a positive integer")
            elif subscription_id in subscription_ids:
                errors.append(
                    f"{prefix}: duplicate subscription_id {subscription_id} "
                    f"(already used by {subscription_ids[subscription_id]})"
                )
            else:
                subscription_ids[subscription_id] = sid
        for field in ("license_url", "author_statement_url"):
            value = source.get(field)
            if value and not is_public_https_url(value):
                errors.append(f"{prefix}.{field}: URL must be an absolute HTTPS URL without credentials")
        chain = source.get("source_chain_review")
        if isinstance(chain, dict):
            for chain_index, item in enumerate(chain.get("sources", [])):
                if not isinstance(item, dict):
                    errors.append(f"{prefix}.source_chain_review.sources[{chain_index}]: record must be an object")
                    continue
                for field in ("repository", "evidence_url"):
                    value = item.get(field)
                    if value and not is_public_https_url(value):
                        errors.append(f"{prefix}.source_chain_review.sources[{chain_index}].{field}: URL must be an absolute HTTPS URL without credentials")
        urls = source.get("subscription_urls")
        if not isinstance(urls, list):
            errors.append(f"{prefix}: subscription_urls must be an array")
            continue
        if source.get("status") in {"restricted", "archived"} and urls:
            errors.append(f"{prefix}: {source.get('status')} source must not expose import URLs")
        if source.get("status") == "listed" and not urls:
            warnings.append(f"{sid}: listed source has no public import URL")
        for route_index, route in enumerate(urls):
            if not isinstance(route, dict):
                errors.append(f"{prefix}.subscription_urls[{route_index}]: route must be an object")
                continue
            if not is_public_https_url(route.get("url")):
                errors.append(f"{prefix}.subscription_urls[{route_index}]: URL must be an absolute HTTPS URL without credentials")
            if not route.get("label"):
                errors.append(f"{prefix}.subscription_urls[{route_index}]: missing label")

    # Validate the searchable app-level rule index. It links to author-hosted subscriptions only.
    rule_doc = read_json(ROOT / "data/rules.json", {})
    rule_items = rule_doc.get("rules", []) if isinstance(rule_doc, dict) else []
    if not isinstance(rule_items, list):
        errors.append("data/rules.json rules must be an array")
        rule_items = []
    if isinstance(rule_doc, dict) and rule_doc.get("count") != len(rule_items):
        errors.append("data/rules.json count must match rules length")
    known_sources = {x.get("id"): x for x in sources if isinstance(x, dict)}
    rule_ids = set()
    rule_tuples = set()
    for index, item in enumerate(rule_items):
        prefix = f"data/rules.json.rules[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix}: record must be an object")
            continue
        for field in ("id", "app", "rule", "category", "source_id", "source_url"):
            if not item.get(field):
                errors.append(f"{prefix}: missing {field}")
        rid = item.get("id")
        if rid in rule_ids:
            errors.append(f"{prefix}: duplicate rule id {rid}")
        rule_ids.add(rid)
        rule_tuple = (str(item.get("app", "")).strip().casefold(), str(item.get("rule", "")).strip().casefold(), str(item.get("source_id", "")).strip().casefold())
        if rule_tuple in rule_tuples:
            errors.append(f"{prefix}: duplicate app/rule/source mapping")
        rule_tuples.add(rule_tuple)
        source = known_sources.get(item.get("source_id"))
        if source is None:
            errors.append(f"{prefix}: unknown source_id {item.get('source_id')}")
        if not is_public_https_url(item.get("source_url")):
            errors.append(f"{prefix}.source_url: URL must be absolute HTTPS")
        elif source and item.get("source_url") not in [x.get("url") for x in source.get("subscription_urls", []) if isinstance(x, dict)]:
            errors.append(f"{prefix}: source_url is not one of the source's declared import URLs")
        freshness = item.get("source_freshness")
        updated_at = item.get("source_updated_at")
        if freshness not in {"current", "stale", "unknown"}:
            errors.append(f"{prefix}: source_freshness must be current, stale, or unknown")
        if updated_at is None:
            if freshness != "unknown":
                errors.append(f"{prefix}: missing source_updated_at must be marked unknown")
        elif not isinstance(updated_at, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", updated_at):
            errors.append(f"{prefix}: source_updated_at must use YYYY-MM-DD")
        elif freshness == "unknown":
            errors.append(f"{prefix}: dated source cannot be marked unknown")

    status_results = status.get("results", []) if isinstance(status, dict) else []
    status_ids = [x.get("id") for x in status_results if isinstance(x, dict)]
    if len(status_ids) != len(set(status_ids)):
        errors.append("status/status.json contains duplicate result IDs")
    missing_status = ids - set(status_ids)
    extra_status = set(status_ids) - ids
    if missing_status:
        warnings.append("sources missing status snapshots: " + ", ".join(sorted(missing_status)))
    if extra_status:
        warnings.append("status contains stale source IDs: " + ", ".join(sorted(extra_status)))

    candidates = candidates_doc.get("candidates", []) if isinstance(candidates_doc, dict) else []
    audit = candidates_doc.get("audit", {}) if isinstance(candidates_doc, dict) else {}
    if not isinstance(audit, dict):
        errors.append("status/candidates.json audit summary must be an object")
        audit = {}
    if audit.get("total_reviewed") != len(candidates):
        errors.append("candidate audit total_reviewed must match candidate count")
    if audit.get("promotion_count") != sum(1 for x in candidates if isinstance(x, dict) and x.get("promotion_eligible") is True):
        errors.append("candidate audit promotion_count mismatch")
    status_counts = audit.get("status_counts", {})
    if not isinstance(status_counts, dict) or sum(int(value) for value in status_counts.values()) != len(candidates):
        errors.append("candidate audit status_counts must sum to candidate count")
    hidden_total = audit.get("hidden_by_author_policy", 0)
    hidden_current = audit.get("hidden_candidate_count", 0)
    promoted_total = audit.get("promoted_count", 0)
    if not all(isinstance(value, int) and value >= 0 for value in (hidden_total, hidden_current, promoted_total)):
        errors.append("candidate audit hidden/promoted counters must be non-negative integers")
    elif hidden_current > hidden_total:
        errors.append("candidate audit hidden_candidate_count cannot exceed cumulative hidden_by_author_policy")
    elif int(audit.get("total_examined", 0) or 0) < len(candidates) + promoted_total + hidden_total:
        errors.append("candidate audit total_examined is smaller than its component counters")
    candidate_names = set()
    for index, candidate in enumerate(candidates):
        if not isinstance(candidate, dict):
            errors.append(f"candidate[{index}] must be an object")
            continue
        name = str(candidate.get("full_name", "")).lower()
        if not name or "/" not in name:
            errors.append(f"candidate[{index}] has invalid full_name")
        if name in candidate_names:
            errors.append(f"duplicate candidate repository: {name}")
        candidate_names.add(name)
        if name in HIDDEN_PUBLICATION_EXCLUSIONS:
            errors.append(f"author-publication-excluded repository leaked into candidates: {name}")
        if not REPO_RE.match(str(candidate.get("repository", ""))):
            errors.append(f"candidate {name}: invalid repository URL")
        if candidate.get("subscription_urls") or candidate.get("import_url"):
            errors.append(f"candidate {name}: candidate must not expose import URLs")
        if candidate.get("audit_decision") == "restricted_hold" or candidate.get("review_status") == "pending_author_confirmation":
            errors.append(f"author-restricted candidate must not be public: {name}")
        if candidate.get("audit_decision") not in {"exclude", "restricted_hold", "hold_evidence", "eligible"}:
            errors.append(f"candidate {name}: missing or invalid audit_decision")
        if not candidate.get("audit_reason"):
            errors.append(f"candidate {name}: missing audit_reason")
        if candidate.get("promotion_eligible") is True and candidate.get("audit_decision") != "eligible":
            errors.append(f"candidate {name}: promotion flag conflicts with audit decision")
    known_repos = {str(x.get("repository", "")).rstrip("/").lower() for x in sources if isinstance(x, dict)}
    for candidate in candidates:
        if isinstance(candidate, dict) and str(candidate.get("repository", "")).rstrip("/").lower() in known_repos:
            errors.append(f"candidate duplicates a formally listed source: {candidate.get('full_name')}")

    events = history.get("events", []) if isinstance(history, dict) else []
    if not isinstance(events, list):
        errors.append("status/history.json events must be an array")
    else:
        for event_index, event in enumerate(events):
            if not isinstance(event, dict) or not event.get("type") or not event.get("at"):
                errors.append("history event missing type or timestamp")
                break
            for field in ("repository", "url"):
                value = event.get(field)
                if value and not is_public_https_url(value):
                    errors.append(f"history event[{event_index}].{field}: URL must be an absolute HTTPS URL without credentials")

    return errors, warnings


if __name__ == "__main__":
    errors, warnings = validate()
    for warning in warnings:
        print("WARNING:", warning)
    for error in errors:
        print("ERROR:", error)
    print(f"Validation finished: {len(errors)} errors, {len(warnings)} warnings")
    sys.exit(1 if errors else 0)
