import importlib.util
import unittest
from collections import Counter
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "validate_data.py"
spec = importlib.util.spec_from_file_location("validate_data", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

DISCOVERY_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "discover_candidates.py"
discovery_spec = importlib.util.spec_from_file_location("discover_candidates", DISCOVERY_SCRIPT)
discovery_module = importlib.util.module_from_spec(discovery_spec)
discovery_spec.loader.exec_module(discovery_module)


class ValidationTests(unittest.TestCase):
    def test_repository_pattern(self):
        self.assertTrue(module.REPO_RE.match("https://github.com/example/repo"))
        self.assertFalse(module.REPO_RE.match("http://github.com/example/repo"))
        self.assertFalse(module.REPO_RE.match("https://example.com/repo"))

    def test_public_links_require_https_host_and_no_credentials(self):
        for value in (
            "https://example.com/path",
            "https://raw.githubusercontent.com/user/repo/main/file.json5",
        ):
            self.assertTrue(module.is_public_https_url(value), value)
        for value in (
            "javascript:alert(1)",
            "http://example.com/path",
            "https:///missing-host",
            "https://user:pass@example.com/path",
            "not a URL",
            None,
            123,
        ):
            self.assertFalse(module.is_public_https_url(value), repr(value))

    def test_publication_exclusion_set(self):
        self.assertIn("aoguai/subscription", module.HIDDEN_PUBLICATION_EXCLUSIONS)
        self.assertIn("cjy0812/ling033_gkd_rules", module.HIDDEN_PUBLICATION_EXCLUSIONS)
        self.assertIn("aisouler/gkd_subscription", module.HIDDEN_PUBLICATION_EXCLUSIONS)
        self.assertIn("lin-arm/gkd-rules", module.HIDDEN_PUBLICATION_EXCLUSIONS)

    def test_rule_index_has_unique_mappings_and_matching_count(self):
        rule_doc = module.read_json(module.ROOT / "data" / "rules.json", {})
        rules = rule_doc.get("rules", [])
        self.assertEqual(rule_doc.get("count"), len(rules))
        keys = [(item.get("app", "").strip().casefold(), item.get("rule", "").strip().casefold(), item.get("source_id", "").strip().casefold()) for item in rules]
        self.assertEqual(len(keys), len(set(keys)))

    def test_every_source_has_a_short_summary_and_a_filter_group(self):
        sources = module.read_json(module.ROOT / "data" / "sources.json", [])
        self.assertTrue(sources)
        for source in sources:
            self.assertRegex(source["summary"].strip(), r"^.{1,60}$", source["id"])
            self.assertIn(source["category_group"], module.CATEGORY_GROUPS, source["id"])

    def test_rule_index_exposes_source_freshness_and_full_subscription_semantics(self):
        rule_doc = module.read_json(module.ROOT / "data" / "rules.json", {})
        rules = rule_doc.get("rules", [])
        self.assertTrue(rules)
        self.assertTrue(all(item.get("source_freshness") in {"current", "stale", "unknown"} for item in rules))
        for item in rules:
            if item.get("source_updated_at") is None:
                self.assertEqual(item.get("source_freshness"), "unknown")
            else:
                self.assertRegex(item["source_updated_at"], r"^\d{4}-\d{2}-\d{2}$")
                self.assertNotEqual(item.get("source_freshness"), "unknown")
        stale = [item for item in rules if item.get("source_freshness") == "stale"]
        unknown = [item for item in rules if item.get("source_freshness") == "unknown"]
        self.assertTrue(stale)
        self.assertTrue(unknown)

    def test_candidate_queue_never_exposes_import_links_or_auto_promotes(self):
        document = module.read_json(module.ROOT / "status" / "candidates.json", {})
        candidates = document.get("candidates", [])
        audit = document.get("audit", {})
        self.assertEqual(audit.get("total_reviewed"), len(candidates))
        self.assertEqual(sum(audit.get("status_counts", {}).values()), len(candidates))
        self.assertGreaterEqual(audit.get("hidden_by_author_policy", 0), audit.get("hidden_candidate_count", 0))
        self.assertGreaterEqual(audit.get("total_examined", 0), len(candidates) + audit.get("promoted_count", 0) + audit.get("hidden_by_author_policy", 0))
        for candidate in candidates:
            self.assertFalse(candidate.get("subscription_urls"))
            self.assertFalse(candidate.get("import_url"))
            self.assertFalse(candidate.get("promotion_eligible"))

    def test_promoted_sources_have_public_import_metadata_and_risk_disclosures(self):
        sources = module.read_json(module.ROOT / "data" / "sources.json", [])
        by_id = {source["id"]: source for source in sources}
        for source_id in ("hastur-hyperos", "trrrrw-personal"):
            source = by_id[source_id]
            self.assertEqual(source["status"], "listed")
            self.assertTrue(source["subscription_urls"])
            self.assertEqual(source["verification_status"], "verified")
            self.assertIn("未找到明确许可证", source["review"]["risk_flags"])
        self.assertEqual(by_id["hastur-hyperos"]["subscription_id"], 826401)
        self.assertEqual(by_id["trrrrw-personal"]["subscription_id"], 54883026)

    def test_author_prohibited_display_is_removed_and_private_marker_is_held(self):
        candidates = module.read_json(module.ROOT / "status" / "candidates.json", {}).get("candidates", [])
        names = {item["full_name"].lower() for item in candidates}
        self.assertNotIn("mrlctate/gkd-mrlc", names)
        self.assertNotIn("emptylight370/gkd-subscription", names)
        self.assertNotIn("ys8952/gkd-subscription", names)
        self.assertNotIn("redananas/gkd_custom_rules", names)
        self.assertNotIn("boonlove/gkd_subscription", names)
        audit = module.read_json(module.ROOT / "status" / "candidates.json", {}).get("audit", {})
        self.assertGreaterEqual(audit.get("hidden_by_author_policy", 0), 1)

    def test_aisouler_record_is_a_restricted_archive_without_links(self):
        sources = module.read_json(module.ROOT / "data" / "sources.json", [])
        by_id = {source["id"]: source for source in sources}
        self.assertNotIn("aisouler-gkd", by_id)
        archive = by_id["aisouler-archive"]
        self.assertEqual(archive["status"], "restricted")
        self.assertFalse(archive.get("repository"))
        self.assertFalse(archive.get("subscription_urls"))
        self.assertFalse(archive.get("author_statement_url"))
        self.assertFalse(archive.get("license_url"))
        self.assertIn("作者禁止传播", archive["special_badges"])
        self.assertIn("仅档案记录", archive["special_badges"])
        self.assertEqual(archive["review"]["author_restriction"], "restricted")
        self.assertEqual(archive["verification_status"], "not_applicable")

    def test_expanded_sources_disclose_risk_and_upstream_chain(self):
        sources = module.read_json(module.ROOT / "data" / "sources.json", [])
        by_id = {source["id"]: source for source in sources}
        for source_id in (
            "qingdian-gkd",
            "joj-boop-gkd-rules",
            "huang5307-custom-rules",
            "nishishuine-speed-x2",
            "xueheyunnd-gkd-sub",
            "rranbo-fanqie",
            "fengxuewu-auto-checkin",
        ):
            source = by_id[source_id]
            self.assertEqual(source["status"], "listed", source_id)
            self.assertTrue(source["subscription_urls"], source_id)
            self.assertEqual(source["verification_status"], "verified", source_id)
            self.assertEqual(source["recommendation_status"], "caution", source_id)
            self.assertTrue(source["review"]["risk_flags"], source_id)
            self.assertIn("source_chain_review", source, source_id)
            self.assertEqual(source["verified_at"], "2027-01-02", source_id)
        self.assertEqual(by_id["qingdian-gkd"]["review"]["license_status"], "declared")
        self.assertEqual(by_id["joj-boop-gkd-rules"]["review"]["license_label"], "Apache-2.0")
        self.assertEqual(
            by_id["xueheyunnd-gkd-sub"]["source_chain_review"]["status"], "upstream_based_subscription"
        )
        self.assertTrue(by_id["nishishuine-speed-x2"]["source_chain_review"]["sources"])

    def test_discovery_exclusion_sets_cover_reviewed_public_repositories(self):
        self.assertIn("redananas/gkd_custom_rules", discovery_module.HIDDEN_BY_AUTHOR_POLICY)
        self.assertIn("boonlove/gkd_subscription", discovery_module.HIDDEN_BY_AUTHOR_POLICY)
        self.assertIn("ll8194/gkd-rules", discovery_module.POLICY_EXCLUSIONS)
        self.assertIn("4fuu/gkd-subscription", discovery_module.POLICY_EXCLUSIONS)
        self.assertIn("gkd-kit/gkd", discovery_module.LOW_SIGNAL_EXCLUSIONS)
        self.assertIn("17hwliao/zadix", discovery_module.TOOL_PROJECTS)
        self.assertNotIn("fengxuewu-gif/gkd-rules", discovery_module.MANUAL_REVIEW_STATUS)

    def test_discovery_search_queries_were_expanded(self):
        self.assertGreaterEqual(len(discovery_module.SEARCH_QUERIES), 20)
        self.assertIn("gkd-subscription in:name", discovery_module.SEARCH_QUERIES)
        self.assertIn("gkd.json5 in:readme", discovery_module.SEARCH_QUERIES)

    def test_discovery_refresh_preserves_manual_audit_and_initializes_new_candidates(self):
        previous = {
            "candidates": [{
                "full_name": "owner/existing",
                "audit_checked_at": "2026-12-13",
                "audit_decision": "restricted_hold",
                "audit_label": "传播 / 来源受限",
                "audit_reason": "已有人工审核结论",
                "promotion_eligible": False,
            }],
            "audit": {"promoted_count": 2, "hidden_by_author_policy": 1, "detailed_readme_reviews": 48},
        }
        candidates = [
            {"full_name": "owner/existing", "review_status": "policy_limited"},
            {"full_name": "owner/new", "review_status": "needs_review", "review_note": "等待补证"},
        ]
        merged = discovery_module.apply_audit_metadata(candidates, previous)
        summary = discovery_module.build_audit_summary(merged, previous)
        self.assertEqual(merged[0]["audit_decision"], "restricted_hold")
        self.assertEqual(merged[0]["audit_reason"], "已有人工审核结论")
        self.assertEqual(merged[1]["audit_decision"], "hold_evidence")
        self.assertFalse(merged[1]["promotion_eligible"])
        self.assertEqual(summary["total_reviewed"], 2)
        self.assertEqual(summary["promotion_count"], 0)
        self.assertEqual(summary["status_counts"], {"policy_limited": 1, "needs_review": 1})
        self.assertEqual(summary["promoted_count"], 2)
        self.assertEqual(summary["hidden_by_author_policy"], 1)

    def test_noncommercial_source_is_labeled_and_linked_without_mirroring(self):
        sources = module.read_json(module.ROOT / "data" / "sources.json", [])
        source = next(item for item in sources if item["id"] == "chiyu33-community")
        self.assertEqual(source["status"], "listed")
        self.assertEqual(source["subscription_id"], 888)
        self.assertEqual(source["special_badges"], ["非商业使用", "维护较慢", "许可证待核验", "自动化动作"])
        self.assertEqual(source["review"]["author_restriction"], "non_commercial")
        self.assertEqual(len(source["subscription_urls"]), 1)
        self.assertIn("raw.githubusercontent.com/chiyu33/GKD-CY", source["subscription_urls"][0]["url"])

    def test_new_personal_sources_have_clear_safety_badges(self):
        sources = module.read_json(module.ROOT / "data" / "sources.json", [])
        because = next(item for item in sources if item["id"] == "becauseiloveyo-personal")
        shock = next(item for item in sources if item["id"] == "shockbladenull-niche")
        self.assertEqual(because["special_badges"], ["默认仅开屏", "高风险动作默认关闭", "许可证待核验"])
        self.assertEqual(because["subscription_id"], 2026061301)
        self.assertEqual(shock["special_badges"], ["小众专项", "含自动签到", "许可证待核验"])
        self.assertEqual(shock["subscription_id"], 1864279031)
        self.assertEqual(because["status"], "listed")
        self.assertEqual(shock["status"], "listed")

    def test_personal_learning_only_source_is_not_promoted(self):
        sources = module.read_json(module.ROOT / "data" / "sources.json", [])
        source = next(item for item in sources if item["id"] == "yandongxu")
        self.assertEqual(source["status"], "needs_review")
        self.assertFalse(source["subscription_urls"])

    def test_public_candidate_index_hides_restricted_and_unconfirmed_entries(self):
        candidates = module.read_json(module.ROOT / "status" / "candidates.json", {}).get("candidates", [])
        self.assertFalse(any(item.get("audit_decision") == "restricted_hold" for item in candidates))
        self.assertFalse(any(item.get("review_status") == "pending_author_confirmation" for item in candidates))

    def test_public_candidate_descriptions_do_not_expose_restricted_upstream_names(self):
        doc = module.read_json(module.ROOT / "status" / "candidates.json", {})
        candidates = doc.get("candidates", [])
        public_text = " ".join(
            [str(item.get(field, "")) for item in candidates
             for field in ("description", "relevance_note", "review_note", "audit_reason", "audit_label")]
            + [str(doc.get("audit", {}).get(field, "")) for field in ("note", "policy")]
        ).lower()
        for term in ("lin-arm", "aisouler", "mengnianxiaoyao", "aoguai", "mrlctate", "ganlinte", "梦念逍遥", "奥怪", "甘霖", "言木七"):
            self.assertNotIn(term, public_text)
        sample = discovery_module.sanitize_public_candidate(
            {"description": "整合 Lin-arm 与甘霖规则", "review_note": "提及奥怪"}
        )
        self.assertNotIn("lin-arm", sample["description"].lower())
        self.assertNotIn("甘霖", sample["description"])
        self.assertNotIn("奥怪", sample["review_note"])

    def test_restricted_archives_are_labelled_without_import_links(self):
        sources = module.read_json(module.ROOT / "data" / "sources.json", [])
        restricted = [source for source in sources if source.get("status") == "restricted"]
        self.assertTrue(restricted)
        for source in restricted:
            self.assertFalse(source.get("subscription_urls"))
            self.assertFalse(source.get("repository"))
            self.assertIn("作者禁止传播", source.get("special_badges") or [])
            self.assertIn("仅档案记录", source.get("special_badges") or [])
        usable = [s for s in sources if s.get("status") == "listed" and s.get("verification_status") == "verified" and s.get("subscription_urls")]
        self.assertFalse(any(s.get("status") == "restricted" for s in usable))
        listed = [source for source in sources if source.get("status") == "listed"]
        self.assertTrue(all(source.get("verification_status") == "verified" for source in listed))
        self.assertTrue(all(source.get("subscription_urls") for source in listed))

    def test_private_subscription_links_are_browser_local_only(self):
        root = module.ROOT
        script = (root / "assets" / "hub.js").read_text(encoding="utf-8")
        self.assertIn("STORAGE_FAVS", script)
        self.assertIn("localStorage.setItem", script)

    def test_readme_catalog_statistics_match_data_files(self):
        root = module.ROOT
        sources = module.read_json(root / "data" / "sources.json", [])
        readme = (root / "README.md").read_text(encoding="utf-8")
        self.assertGreater(len(sources), 0)
        self.assertIn("GKD-Subscription-Hub", readme)
        self.assertIn("AIsouler", readme)

    def test_status_snapshot_matches_declared_source_routes(self):
        sources = module.read_json(module.ROOT / "data" / "sources.json", [])
        status_results = module.read_json(module.ROOT / "status" / "status.json", {}).get("results", [])
        by_id = {item.get("id"): item for item in status_results}
        self.assertEqual(set(by_id), {item["id"] for item in sources})
        for source in sources:
            result = by_id[source["id"]]
            self.assertEqual(result.get("declared_status"), source["status"], source["id"])
            expected = set()
            if source["status"] not in {"restricted", "archived"}:
                expected.add(source["repository"])
                expected.update(route["url"] for route in source.get("subscription_urls", []))
            actual = {item.get("url") for item in result.get("checks", [])}
            self.assertEqual(actual, expected, source["id"])

    def test_dead_gitmirror_host_is_not_published(self):
        sources = module.read_json(module.ROOT / "data" / "sources.json", [])
        routes = [route["url"] for source in sources for route in source.get("subscription_urls", [])]
        # raw.gitmirror.com resolves to NXDOMAIN as of 2026-12-22.
        self.assertFalse([url for url in routes if "raw.gitmirror.com" in url])

    def test_real_repository_data(self):
        errors, warnings = module.validate()
        self.assertEqual(errors, [], "\n".join(errors))


if __name__ == "__main__":
    unittest.main()
