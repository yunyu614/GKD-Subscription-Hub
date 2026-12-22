import functools
import json
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = [
    "index.html", "status.html", "candidates.html", "source.html",
    "history.html", "compare.html", "lineage.html", "export.html",
    "guide.html", "ecosystem.html", "download.html", "favorites.html",
]

class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass

class BrowserSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(QuietHandler, directory=str(ROOT))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.thread.join(timeout=2)

    def test_all_pages_render_without_horizontal_page_overflow(self):
        for width in (360, 390, 430, 768, 1280, 1440):
            page = self.browser.new_page(viewport={"width": width, "height": 900})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            for path in PAGES:
                response = page.goto(f"{self.base}/{path}", wait_until="networkidle")
                self.assertIsNotNone(response, path)
                self.assertEqual(response.status, 200, path)
                page.wait_for_timeout(100)
                overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth")
                self.assertFalse(overflow, f"{path} overflows at {width}px")
            self.assertEqual(errors, [])
            page.close()

    def test_all_pages_have_no_uncaught_runtime_or_console_errors(self):
        for path in PAGES:
            page = self.browser.new_page(viewport={"width": 390, "height": 844})
            runtime_errors = []
            console_errors = []
            page.on("pageerror", lambda error: runtime_errors.append(str(error)))
            page.on(
                "console",
                lambda message: console_errors.append(message.text)
                if message.type == "error" else None,
            )
            response = page.goto(f"{self.base}/{path}", wait_until="networkidle")
            self.assertIsNotNone(response, path)
            self.assertEqual(response.status, 200, path)
            page.wait_for_timeout(200)
            self.assertEqual(runtime_errors, [], f"{path} uncaught runtime errors")
            self.assertEqual(console_errors, [], f"{path} console errors")
            page.close()

    def test_brand_title_is_readable_across_phone_widths(self):
        for width in (320, 340, 360, 390, 430):
            page = self.browser.new_page(viewport={"width": width, "height": 844})
            page.goto(f"{self.base}/index.html", wait_until="networkidle")
            title = page.locator(".workspace-topbar .brand-name")
            self.assertTrue(title.is_visible(), f"brand title hidden at {width}px")
            size = page.locator(".workspace-topbar .brand-name").evaluate("el => parseFloat(getComputedStyle(el).fontSize)")
            self.assertGreaterEqual(size, 14, f"brand title too small at {width}px: {size}px")
            self.assertLessEqual(size, 16, f"brand title too large at {width}px: {size}px")
            page.close()

    def test_desktop_sidebar_is_exposed_to_accessibility_tree(self):
        page = self.browser.new_page(viewport={"width": 1280, "height": 900})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        sidebar = page.locator(".workspace-sidebar")
        self.assertEqual(sidebar.get_attribute("aria-hidden"), "false")
        self.assertFalse(sidebar.evaluate("el => el.inert"))
        self.assertTrue(sidebar.locator("a").first.is_visible())
        page.close()

    def test_rule_index_discloses_source_freshness(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        self.assertGreater(page.locator(".rule-freshness.stale").count(), 0)
        self.assertGreater(page.locator(".rule-freshness.unknown").count(), 0)
        self.assertIn("已超过 180 天", page.locator(".rule-freshness.stale").first.inner_text())
        self.assertIn("未注明", page.locator(".rule-freshness.unknown").first.inner_text())
        page.close()

    def test_candidate_queue_reports_promoted_sources(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/candidates.html", wait_until="networkidle")
        audit = json.loads((ROOT / "status/candidates.json").read_text(encoding="utf-8"))["audit"]
        self.assertEqual(page.locator("#promotedCount").inner_text(), str(audit["promoted_count"]))
        self.assertEqual(page.locator("#total").inner_text(), str(audit["total_reviewed"]))
        self.assertEqual(page.locator("#rows").get_by_text("mrlctate/gkd-mrlc").count(), 0)
        page.close()

    def test_mobile_drawer_opens_and_closes(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        button = page.locator(".workspace-menu-button")
        self.assertTrue(page.locator(".workspace-sidebar").evaluate("el => el.inert"))
        button.click()
        self.assertEqual(button.get_attribute("aria-expanded"), "true")
        self.assertEqual(button.get_attribute("aria-controls"), "workspace-sidebar")
        self.assertEqual(page.locator("body").evaluate("el => el.style.overflow"), "hidden")
        self.assertFalse(page.locator(".workspace-sidebar").evaluate("el => el.getAttribute('aria-hidden') === 'true'"))
        self.assertFalse(page.locator(".workspace-sidebar").evaluate("el => el.inert"))
        self.assertTrue(page.locator("body").evaluate("el => el.classList.contains('workspace-menu-open')"))
        page.keyboard.press("Escape")
        self.assertEqual(button.get_attribute("aria-expanded"), "false")
        self.assertTrue(page.locator(".workspace-sidebar").evaluate("el => el.inert"))
        self.assertEqual(page.locator("body").evaluate("el => el.style.overflow"), "")
        self.assertTrue(button.evaluate("el => el === document.activeElement"))
        button.click()
        page.locator(".workspace-overlay").click(position={"x": 350, "y": 400})
        self.assertEqual(button.get_attribute("aria-expanded"), "false")
        page.close()

    def test_shared_clipboard_falls_back_when_permission_is_denied(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        result = page.evaluate("""async () => {
            Object.defineProperty(navigator, 'clipboard', {
                configurable: true,
                value: {writeText: async () => { throw new Error('permission denied'); }}
            });
            document.execCommand = () => true;
            const copied = await GKDCopy.writeText('fallback payload');
            return {copied, temporaryFields: document.querySelectorAll('textarea[readonly]').length};
        }""")
        self.assertTrue(result["copied"])
        self.assertEqual(result["temporaryFields"], 0)
        page.close()

    def test_clipboard_helper_is_shared_by_copy_pages(self):
        for path in ("index.html", "source.html", "favorites.html"):
            page = self.browser.new_page()
            page.goto(f"{self.base}/{path}", wait_until="networkidle")
            self.assertTrue(page.evaluate("Boolean(window.GKDCopy)"), path)
            self.assertEqual(page.locator('script[src="./assets/clipboard.js"]').count(), 1, path)
            page.close()

    def test_private_subscription_links_are_local_and_copyable(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        url = "https://example.com/gkd.json5"
        page.locator("#privateLinkInput").fill(url)
        page.locator("#privateLinkAdd").click()
        self.assertTrue(page.locator(".private-link-row").is_visible())
        stored = page.evaluate("localStorage.getItem('gkd-hub-private-links-v1')")
        self.assertEqual(json.loads(stored), [url])

        page.evaluate("""() => {
            Object.defineProperty(window, 'GKDCopy', {
                configurable: true,
                value: {
                    writeText: async value => {
                        window.__privateCopied = value;
                        return true;
                    }
                }
            });
        }""")
        page.locator('[data-private-copy="0"]').click()
        page.wait_for_function("window.__privateCopied === 'https://example.com/gkd.json5'")
        self.assertEqual(page.evaluate("window.__privateCopied"), url)

        page.reload(wait_until="networkidle")
        self.assertTrue(page.locator(".private-link-row").is_visible())
        page.locator('[data-private-remove="0"]').click()
        self.assertEqual(
            page.evaluate("localStorage.getItem('gkd-hub-private-links-v1')"),
            "[]",
        )
        page.close()

    def test_source_detail_favorite_is_explicit(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        source_id = page.locator("[data-fav]").first.get_attribute("data-fav")
        page.goto(f"{self.base}/source.html?id={source_id}", wait_until="networkidle")
        button = page.locator("#favoriteToggle")
        self.assertEqual(button.get_attribute("aria-pressed"), "false")
        stored = page.evaluate("JSON.parse(localStorage.getItem('gkd-hub-favorites') || '[]')")
        self.assertNotIn(source_id, stored)
        button.click()
        self.assertEqual(button.get_attribute("aria-pressed"), "true")
        page.close()

    def test_source_detail_surfaces_caution_and_special_risk_badges(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/source.html?id=volcano", wait_until="networkidle")
        self.assertIn("需谨慎", page.locator(".meta").inner_text())
        self.assertIn("AI 生成", page.locator(".meta").inner_text())
        self.assertIn("许可证待核验", page.locator(".meta").inner_text())
        self.assertIn("收录提醒", page.locator("#content").inner_text())
        page.close()

    def test_favorites_store_normalizes_and_handles_storage_errors(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        result = page.evaluate("""() => {
            localStorage.setItem('gkd-hub-favorites', JSON.stringify(['one', 'one', 7, null, '', 'two']));
            const normalized = GKDFavorites.read();
            const toggled = GKDFavorites.toggle('two');
            Storage.prototype.setItem = () => { throw new DOMException('quota exceeded', 'QuotaExceededError'); };
            const blockedWrite = GKDFavorites.write(['three']);
            return {normalized, toggled: toggled.active, blockedWrite};
        }""")
        self.assertEqual(result["normalized"], ["one", "two"])
        self.assertFalse(result["toggled"])
        self.assertFalse(result["blockedWrite"])
        page.close()

    def test_favorites_pages_use_one_shared_store(self):
        for path in ("index.html", "source.html", "favorites.html", "export.html"):
            page = self.browser.new_page()
            page.goto(f"{self.base}/{path}", wait_until="networkidle")
            self.assertTrue(page.evaluate("Boolean(window.GKDFavorites)"), path)
            self.assertEqual(page.locator('script[src="./assets/favorites-store.js"]').count(), 1, path)
            page.close()

    def test_favorites_can_be_added_listed_and_removed(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        favorite = page.locator("[data-fav]").first
        source_id = favorite.get_attribute("data-fav")
        favorite.click()
        stored = page.evaluate("JSON.parse(localStorage.getItem('gkd-hub-favorites') || '[]')")
        self.assertIn(source_id, stored)
        page.goto(f"{self.base}/favorites.html", wait_until="networkidle")
        self.assertEqual(page.locator(".fav-row").count(), 1)
        page.locator("[data-remove]").click()
        self.assertEqual(page.locator(".fav-row").count(), 0)
        page.close()

    def test_download_center_uses_cached_external_script(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/download.html", wait_until="networkidle")
        self.assertEqual(page.locator('script[src="./assets/download.js"]').count(), 1)
        self.assertEqual(page.locator("script:not([src])").count(), 0)
        self.assertGreater(page.locator(".release-item").count(), 0)
        page.close()

    def test_download_center_displays_official_apk_links(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/download.html", wait_until="networkidle")
        manifest = page.evaluate("fetch('./data/gkd-releases.json').then(r => r.json())")
        stable = next(x for x in manifest["releases"] if not x["prerelease"] and not x["draft"])
        self.assertIn(manifest["latest_stable_tag"], page.locator("#syncInfo").inner_text())
        links = page.locator(".asset-download")
        self.assertGreater(links.count(), 0)
        for link in links.all():
            href = link.get_attribute("href")
            self.assertTrue(href.startswith("https://github.com/gkd-kit/gkd/releases/download/"))
            self.assertTrue(href.lower().endswith(".apk"))
            self.assertIsNone(link.get_attribute("target"))
        self.assertIn(stable["tag"], page.locator(".release-item").first.inner_text())
        self.assertIn("SHA-256", page.locator(".release-item").first.inner_text())
        page.locator('[data-filter="preview"]').click()
        self.assertTrue(all("预览版" in x.inner_text() for x in page.locator(".release-item").all()))
        page.locator('[data-filter="all"]').click()
        self.assertGreater(page.locator(".release-item").count(), len(manifest["releases"]) - 1)
        page.close()

    def test_download_center_asset_rows_fit_narrow_mobile_viewports(self):
        for width in (320, 340, 360, 390, 560, 760, 761):
            page = self.browser.new_page(viewport={"width": width, "height": 900})
            page.goto(f"{self.base}/download.html", wait_until="networkidle")
            self.assertFalse(
                page.evaluate("document.documentElement.scrollWidth > window.innerWidth"),
                f"download center overflows at {width}px",
            )
            for row in page.locator(".asset-row").all():
                row_box = row.bounding_box()
                button_box = row.locator(".asset-download").bounding_box()
                self.assertIsNotNone(row_box)
                self.assertIsNotNone(button_box)
                self.assertGreaterEqual(button_box["x"], row_box["x"] - 1)
                self.assertLessEqual(
                    button_box["x"] + button_box["width"],
                    row_box["x"] + row_box["width"] + 1,
                    f"download action escapes its asset row at {width}px",
                )
                self.assertGreaterEqual(button_box["height"], 36)
            page.close()

    def test_download_center_shows_recoverable_error_when_release_index_fails(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.route("**/data/gkd-releases.json", lambda route: route.abort())
        page.goto(f"{self.base}/download.html", wait_until="networkidle")
        self.assertIn("无法读取本站版本索引", page.locator("#syncInfo").inner_text())
        error_text = page.locator("#releaseList").inner_text()
        self.assertIn("本站版本索引暂不可用", error_text)
        self.assertIn("请稍后重试", error_text)
        self.assertNotIn("Failed to fetch", error_text)
        self.assertIn("页面不会要求你跳转到 Releases 页面寻找 APK", error_text)
        self.assertEqual(page.locator(".asset-download").count(), 0)
        page.close()

    def test_candidate_summary_is_derived_from_audit_records(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/candidates.html", wait_until="networkidle")
        expected = page.evaluate("fetch('./status/candidates.json').then(r => r.json()).then(d => ({total:d.candidates.length, eligible:d.candidates.filter(x => x.audit_decision === 'eligible').length, excluded:d.candidates.filter(x => x.audit_decision === 'exclude').length}))")
        self.assertEqual(page.locator("#total").inner_text(), str(expected["total"]))
        self.assertEqual(page.locator("#eligibleCount").inner_text(), str(expected["eligible"]))
        self.assertEqual(page.locator("#excludeCount").inner_text(), str(expected["excluded"]))
        self.assertEqual(page.locator("#restrictedCount").inner_text(), str(json.loads((ROOT / "status/candidates.json").read_text(encoding="utf-8"))["audit"]["hidden_candidate_count"]))
        self.assertEqual(page.locator("#restrictedTotal").inner_text(), str(json.loads((ROOT / "status/candidates.json").read_text(encoding="utf-8"))["audit"]["hidden_by_author_policy"]))
        page.locator("#decision").select_option("restricted_hold")
        self.assertIn("显示", page.locator("#count").inner_text())
        page.close()

    def test_status_filter_separates_archived_repositories_from_line_failures(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/status.html", wait_until="networkidle")
        page.locator('#filterChips [data-line="archived"]').click()
        rows = page.locator("#rows .listing-row")
        self.assertGreater(rows.count(), 0)
        for row in rows.all():
            self.assertIn("上游仓库已归档", row.inner_text())
        page.close()

    def test_export_import_merges_only_known_favorites(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/export.html", wait_until="networkidle")
        known = page.evaluate("fetch('./data/sources.json').then(r => r.json()).then(x => x[0].id)")
        page.evaluate("localStorage.setItem('gkd-hub-favorites', JSON.stringify(['stale-old-id']))")
        page.locator("#fav-import").set_input_files({
            "name": "favorites.json",
            "mimeType": "application/json",
            "buffer": b'{"schema":"gkd-hub-favorites.v1","favorites":["' + known.encode() + b'","not-a-real-source"]}'
        })
        stored = page.evaluate("JSON.parse(localStorage.getItem('gkd-hub-favorites') || '[]')")
        self.assertEqual(stored, [known])
        self.assertIn("已恢复并合并收藏", page.locator("#fav-count").inner_text())
        page.close()

    def test_favorite_import_waits_for_source_index_before_filtering(self):
        catalog = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
        known = catalog[0]["id"]
        existing = next(item["id"] for item in catalog if item["id"] != known)
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.add_init_script("""(() => {
            const original = window.fetch.bind(window);
            window.fetch = (input, ...args) => {
                if (String(input).includes("/data/sources.json")) {
                    return new Promise((resolve, reject) => {
                        setTimeout(() => original(input, ...args).then(resolve, reject), 1200);
                    });
                }
                return original(input, ...args);
            };
        })();""")
        page.goto(f"{self.base}/export.html", wait_until="domcontentloaded")
        page.evaluate("localStorage.setItem('gkd-hub-favorites', JSON.stringify([" + json.dumps(existing) + "]))")
        page.locator("#fav-import").set_input_files({
            "name": "favorites.json",
            "mimeType": "application/json",
            "buffer": json.dumps({"favorites": [known]}).encode("utf-8"),
        })
        page.wait_for_function(
            "JSON.parse(localStorage.getItem('gkd-hub-favorites') || '[]').includes(" + json.dumps(known) + ")"
        )
        stored = page.evaluate("JSON.parse(localStorage.getItem('gkd-hub-favorites') || '[]')")
        self.assertEqual(stored, [existing, known])
        self.assertIn("已恢复并合并收藏", page.locator("#fav-count").inner_text())
        page.close()

    def test_csv_export_waits_for_source_index(self):
        known = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))[0]["id"]
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.add_init_script("""(() => {
            const original = window.fetch.bind(window);
            window.fetch = (input, ...args) => {
                if (String(input).includes("/data/sources.json")) {
                    return new Promise((resolve, reject) => {
                        setTimeout(() => original(input, ...args).then(resolve, reject), 1200);
                    });
                }
                return original(input, ...args);
            };
        })();""")
        page.goto(f"{self.base}/export.html", wait_until="domcontentloaded")
        with page.expect_download() as pending:
            page.locator("#csv").click()
        download = pending.value
        content = Path(download.path()).read_text(encoding="utf-8-sig")
        self.assertIn(known, content)
        self.assertGreater(len(content.splitlines()), 1)
        page.close()

    def test_comparison_page_builds_comparison_for_selected_sources(self):
        page = self.browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(f"{self.base}/compare.html", wait_until="networkidle")
        page.wait_for_function("document.querySelector('#a').options.length > 2")
        values = page.locator("#a option").evaluate_all("(xs) => xs.slice(1,3).map(x => x.value)")
        page.locator("#a").select_option(values[0])
        page.locator("#b").select_option(values[1])
        page.locator("#compare").click()
        self.assertGreater(page.locator("#result table tbody tr").count(), 5)
        page.close()

    def test_compare_and_lineage_toolbars_reflow_on_mobile(self):
        for width, expected_compare, expected_lineage in (
            (390, 1, 1),
            (1440, 3, 2),
        ):
            page = self.browser.new_page(viewport={"width": width, "height": 900})
            page.goto(f"{self.base}/compare.html", wait_until="networkidle")
            compare_columns = page.locator(".compare-toolbar").evaluate(
                "el => getComputedStyle(el).gridTemplateColumns.split(' ').length"
            )
            self.assertEqual(compare_columns, expected_compare, f"compare at {width}px")
            page.goto(f"{self.base}/lineage.html", wait_until="networkidle")
            lineage_columns = page.locator(".lineage-toolbar").evaluate(
                "el => getComputedStyle(el).gridTemplateColumns.split(' ').length"
            )
            self.assertEqual(lineage_columns, expected_lineage, f"lineage at {width}px")
            page.close()

    def test_directory_copy_button_obeys_verified_entry_gate(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        declared = page.evaluate(
            "fetch('./data/sources.json').then(r => r.json()).then(items => "
            "Object.fromEntries(items.map(item => [item.id, (item.subscription_urls || []).map(route => route.url)])))"
        )
        rows = page.locator(".dashboard-catalog .source-item")
        self.assertGreater(rows.count(), 0)
        for row in rows.all():
            eligible = row.get_attribute("data-copy-eligible") == "true"
            urls = declared[row.get_attribute("data-id")]
            copied = row.locator("[data-copy]").evaluate_all("els => els.map(el => el.getAttribute('data-copy'))")
            # Every copy button points at a declared route, and only verified listed entries get any.
            self.assertEqual(copied, urls if eligible else [], row.get_attribute("data-id"))
        page.close()

    def test_homepage_download_is_a_clear_entry_to_dedicated_center(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        entry = page.locator(".download-entry[data-gkd-release]")
        self.assertTrue(entry.is_visible())
        self.assertEqual(entry.get_attribute("href"), "./download.html")
        self.assertIn("GKD 应用下载中心", entry.inner_text())
        self.assertFalse(entry.locator("[data-apk]").count())
        self.assertIn("正式版", entry.locator("[data-version]").inner_text())
        page.close()

    def test_mobile_navigation_control_is_visibly_labeled(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        button = page.locator(".workspace-menu-button")
        self.assertTrue(button.is_visible())
        self.assertIn("导航菜单", button.inner_text())
        self.assertGreaterEqual(button.bounding_box()["height"], 40)
        page.close()

    def test_closed_mobile_drawer_is_not_keyboard_focusable(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        page.keyboard.press("Tab")
        button = page.locator(".workspace-menu-button")
        self.assertTrue(button.evaluate("el => el === document.activeElement"))
        outline = button.evaluate("el => getComputedStyle(el).outlineStyle")
        self.assertNotEqual(outline, "none")
        page.close()

    def test_mobile_drawer_traps_keyboard_focus(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        page.locator(".workspace-menu-button").click()
        links = page.locator("#workspace-sidebar a[href]")
        first = links.first
        last = links.last
        first.focus()
        page.keyboard.press("Shift+Tab")
        self.assertTrue(last.evaluate("el => el === document.activeElement"))
        page.keyboard.press("Tab")
        self.assertTrue(first.evaluate("el => el === document.activeElement"))
        page.close()

    def test_first_party_runtime_resources_load_without_http_errors(self):
        for path in PAGES:
            page = self.browser.new_page(viewport={"width": 390, "height": 844})
            failures = []
            page.on("response", lambda response: failures.append(
                f"{response.status} {response.url}"
            ) if response.url.startswith(self.base) and response.status >= 400
              and response.request.resource_type in {"document", "script", "stylesheet", "xhr", "fetch"} else None)
            page.on("requestfailed", lambda request: failures.append(
                f"failed {request.url}: {request.failure}"
            ) if request.url.startswith(self.base)
              and request.resource_type in {"document", "script", "stylesheet", "xhr", "fetch"} else None)
            response = page.goto(f"{self.base}/{path}", wait_until="networkidle")
            self.assertIsNotNone(response, path)
            self.assertEqual(response.status, 200, path)
            page.wait_for_timeout(150)
            self.assertEqual(failures, [], f"{path} has broken first-party runtime resources")
            page.close()

    def test_github_star_entry_is_visible_on_every_page(self):
        expected = "https://github.com/yunyu614/GKD-Subscription-Hub"
        for path in PAGES:
            page = self.browser.new_page(viewport={"width": 390, "height": 844})
            page.goto(f"{self.base}/{path}", wait_until="networkidle")
            cta = page.locator(".workspace-star-cta")
            self.assertTrue(cta.is_visible(), path)
            self.assertEqual(cta.get_attribute("href"), expected, path)
            self.assertIn("Star", cta.inner_text(), path)
            page.close()

    def test_homepage_star_card_can_be_dismissed_persistently(self):
        page = self.browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(f"{self.base}/index.html", wait_until="networkidle")
        card = page.locator(".star-guide-card")
        self.assertTrue(card.is_visible())
        self.assertEqual(
            card.locator("[data-star-cta]").get_attribute("href"),
            "https://github.com/yunyu614/GKD-Subscription-Hub",
        )
        card.locator(".star-guide-dismiss").click()
        self.assertFalse(card.count())
        page.reload(wait_until="networkidle")
        self.assertFalse(page.locator(".star-guide-card").count())
        page.close()


    def test_mobile_header_preserves_brand_and_icon_geometry_without_overflow(self):
        # Check every page because homepage-only CSS is loaded after the shared shell.
        # Intermediate widths catch flex compression that endpoint-only tests can miss.
        for width in (320, 340, 360, 390, 430):
            for path in PAGES:
                page = self.browser.new_page(viewport={"width": width, "height": 844})
                page.goto(f"{self.base}/{path}", wait_until="networkidle")
                brand = page.locator(".workspace-topbar > .workspace-brand")
                name = brand.locator(".brand-name")
                mark = brand.locator(".workspace-mark")
                menu = page.locator(".workspace-menu-button")
                actions = page.locator(".workspace-top-actions")
                star = page.locator(".workspace-star-cta")
                self.assertTrue(brand.is_visible(), f"{path}: brand hidden at {width}px")
                self.assertEqual(name.inner_text(), "GKD 订阅中心", path)
                self.assertTrue(name.is_visible(), f"{path}: brand title hidden at {width}px")
                self.assertFalse(name.evaluate(
                    "el => el.scrollWidth > el.clientWidth + 1"
                ), f"{path}: brand name clipped at {width}px")
                self.assertTrue(menu.locator(".menu-label").is_visible(), f"{path}: menu label hidden")
                self.assertTrue(star.is_visible(), f"{path}: Star hidden")
                mark_box = mark.bounding_box()
                self.assertIsNotNone(mark_box, f"{path}: brand mark has no layout box")
                self.assertGreaterEqual(mark_box["width"], 27, f"{path}: brand mark compressed")
                self.assertLessEqual(abs(mark_box["width"] - mark_box["height"]), 1,
                                     f"{path}: brand mark is distorted at {width}px")
                bars = menu.locator(".menu-glyph i").evaluate_all(
                    "els => els.map(el => { const r = el.getBoundingClientRect(); return {w:r.width,h:r.height}; })"
                )
                self.assertEqual(len(bars), 3, f"{path}: menu icon must have three bars")
                self.assertTrue(all(bar["w"] >= 16 and 1.5 <= bar["h"] <= 2.5 for bar in bars),
                                f"{path}: menu icon bars are compressed or distorted: {bars}")
                self.assertLessEqual(max(bar["w"] for bar in bars) - min(bar["w"] for bar in bars), 0.5,
                                     f"{path}: menu icon bars have inconsistent widths")
                menu_box = menu.bounding_box()
                brand_box = brand.bounding_box()
                actions_box = actions.bounding_box()
                star_box = star.bounding_box()
                self.assertLessEqual(menu_box["x"] + menu_box["width"], brand_box["x"] + 1,
                                     f"{path}: menu overlaps brand at {width}px")
                self.assertLessEqual(brand_box["x"] + brand_box["width"], actions_box["x"] + 1,
                                     f"{path}: brand overlaps actions at {width}px")
                self.assertGreaterEqual(star_box["x"], actions_box["x"] - 1,
                                        f"{path}: Star CTA escaped its action area")
                self.assertFalse(page.evaluate(
                    "document.documentElement.scrollWidth > window.innerWidth"
                ), f"{path}: page overflows at {width}px")
                page.close()


if __name__ == "__main__":
    unittest.main()
