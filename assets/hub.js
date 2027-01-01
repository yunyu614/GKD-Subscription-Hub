(() => {
  "use strict";

  const STORAGE_FAVS = "gkd_hub_favs_v2";
  const STORAGE_COMPARE = "gkd_hub_compare_v2";
  const STORAGE_THEME = "gkd_hub_theme_v2";

  const MIRRORS = [
    {
      id: "jsdelivr",
      label: "jsDelivr CDN (推荐)",
      transform: (u) => {
        const m = u.match(/^https:\/\/raw\.githubusercontent\.com\/([^/]+)\/([^/]+)\/([^/]+)\/(.+)$/);
        return m ? `https://cdn.jsdelivr.net/gh/${m[1]}/${m[2]}@${m[3]}/${m[4]}` : u;
      }
    },
    { id: "origin", label: "原始直链", transform: (u) => u },
    {
      id: "ghproxy",
      label: "GHProxy 加速",
      transform: (u) => (u.startsWith("https://raw.githubusercontent.com/") || u.startsWith("https://github.com/"))
        ? `https://ghfast.top/${u}` : u
    }
  ];

  const COMBO_PRESETS = [
    {
      id: "minimal-splash",
      title: "极简开屏跳过方案",
      badge: "零误触首选",
      desc: "仅保留 1 个高口碑主力综合订阅（默认只开开屏跳过），省电、无误触，适合第一次用 GKD 的用户。",
      ids: ["ganlinte"]
    },
    {
      id: "daily-balanced",
      title: "日常全能主力方案",
      badge: "推荐搭配",
      desc: "1 个主力综合订阅 + 1 个轻量补充规则，覆盖开屏、更新弹窗与常见信息流弹窗。",
      ids: ["ganlinte", "ckylin-extras"]
    },
    {
      id: "hyperos-power",
      title: "小米 / HyperOS 专属组合",
      badge: "机型特化",
      desc: "主力综合订阅 + 小米 HyperOS 系统安全弹窗与安装器自动确认专项规则。",
      ids: ["ganlinte", "hastur-hyperos", "mxdexrazero-hyperos"]
    }
  ];

  const state = {
    sources: [],
    statusMap: new Map(),
    releases: null,
    checkedAt: "",
    view: "discover",
    query: "",
    category: "ALL",
    sort: "stars",
    mirror: "jsdelivr",
    favs: new Set(loadJson(STORAGE_FAVS, [])),
    compare: new Set(loadJson(STORAGE_COMPARE, []))
  };

  function loadJson(key, fallback) {
    try { return JSON.parse(localStorage.getItem(key) || "null") ?? fallback; } catch { return fallback; }
  }
  function saveSet(key, set) {
    try { localStorage.setItem(key, JSON.stringify([...set])); } catch {}
  }
  function esc(str) {
    return String(str ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;", "'": "&#39;" }[c]));
  }

  function applyMirror(url) {
    if (!url) return "";
    const m = MIRRORS.find((x) => x.id === state.mirror) || MIRRORS[0];
    return m.transform(url);
  }

  function bestSubUrl(src) {
    const list = src.subscription_urls || [];
    if (!list.length) return "";
    if (state.mirror === "jsdelivr") {
      const cdn = list.find((u) => (u.url || "").includes("jsdelivr"));
      if (cdn) return cdn.url;
    }
    return applyMirror(list[0].url || "");
  }

  function isAvailable(src) {
    return src.status === "listed" && (src.subscription_urls || []).length > 0;
  }

  function notesText(src) {
    if (Array.isArray(src.notes)) return src.notes.join("；");
    return typeof src.notes === "string" ? src.notes : "";
  }

  function statusLabel(src) {
    if (src.status === "restricted") return { text: "仅档案记录", cls: "tag-warn" };
    if (src.status === "needs_review") return { text: "待核验", cls: "tag-warn" };
    if (src.status === "archived") return { text: "已归档", cls: "tag-warn" };
    if (src.status === "broken") return { text: "已失效", cls: "tag-warn" };
    if (src.recommendation_status === "recommended") return { text: "主力推荐", cls: "tag-ok" };
    return { text: src.category || "订阅", cls: "tag-accent" };
  }

  function getMeta(id) {
    return state.statusMap.get(id)?.repo_metadata || {};
  }

  let toastTimer = null;
  function showToast(msg) {
    const el = document.getElementById("toast");
    if (!el) return;
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2200);
  }

  async function copyText(text, label = "已复制到剪贴板") {
    try {
      await navigator.clipboard.writeText(text);
      showToast(label);
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      showToast(label);
    }
  }

  function initTheme() {
    const saved = localStorage.getItem(STORAGE_THEME);
    const dark = saved ? saved === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
    document.documentElement.setAttribute("data-theme", dark ? "dark" : "light");
    const btn = document.getElementById("theme-toggle");
    if (btn) btn.textContent = dark ? "浅色" : "深色";
  }

  function toggleTheme() {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem(STORAGE_THEME, next);
    const btn = document.getElementById("theme-toggle");
    if (btn) btn.textContent = next === "dark" ? "浅色" : "深色";
  }

  function setView(view) {
    state.view = view;
    if (location.hash !== `#${view}`) history.replaceState(null, "", `#${view}`);
    document.querySelectorAll(".nav-tab").forEach((b) => b.classList.toggle("active", b.dataset.view === view));
    document.querySelectorAll(".view-section").forEach((sec) => sec.classList.toggle("hidden", sec.id !== `view-${view}`));
    renderCurrentView();
  }

  function updateBadges() {
    const favBadge = document.getElementById("badge-favs");
    const cmpBadge = document.getElementById("badge-compare");
    if (favBadge) { favBadge.textContent = String(state.favs.size); favBadge.classList.toggle("hidden", state.favs.size === 0); }
    if (cmpBadge) { cmpBadge.textContent = String(state.compare.size); cmpBadge.classList.toggle("hidden", state.compare.size === 0); }
  }

  function filteredSources() {
    const q = state.query.trim().toLowerCase();
    return state.sources
      .filter((s) => {
        if (state.category !== "ALL" && s.category_group !== state.category) return false;
        if (!q) return true;
        const hay = [s.name, s.id, s.summary, s.category, s.category_group, ...(s.special_badges || [])].join(" ");
        return hay.toLowerCase().includes(q);
      })
      .sort((a, b) => {
        const rank = (s) => (isAvailable(s) ? 0 : 1);
        if (rank(a) !== rank(b)) return rank(a) - rank(b);
        if (state.sort === "name") return (a.name || "").localeCompare(b.name || "");
        if (state.sort === "updated") return (getMeta(b.id).pushed_at || "").localeCompare(getMeta(a.id).pushed_at || "");
        return (getMeta(b.id).stars || 0) - (getMeta(a.id).stars || 0);
      });
  }

  function renderSubCard(s) {
    const meta = getMeta(s.id);
    const stars = meta.stars ? `★ ${meta.stars.toLocaleString()}` : "";
    const pushed = meta.pushed_at ? `更新 ${meta.pushed_at.slice(0, 10)}` : "更新时间未知";
    const subUrl = bestSubUrl(s);
    const isFav = state.favs.has(s.id);
    const isCmp = state.compare.has(s.id);
    const badge = statusLabel(s);
    const lineCount = (s.subscription_urls || []).length;

    return `
      <article class="card">
        <div class="card-head">
          <h3 class="card-title">${esc(s.name)}</h3>
          <span class="tag ${badge.cls}">${esc(badge.text)}</span>
        </div>
        <p class="card-desc">${esc(s.summary || "GKD 社区规则订阅。")}</p>
        <div class="meta-row">
          ${stars ? `<span class="tag">${stars}</span>` : ""}
          <span class="tag">${esc(pushed)}</span>
          <span class="tag">${lineCount ? `${lineCount} 条线路` : "无导入入口"}</span>
        </div>
        <div class="card-actions">
          ${subUrl ? `<button class="btn btn-primary btn-sm" data-act="copy" data-url="${esc(subUrl)}">复制订阅</button>` : ""}
          ${subUrl ? `<a class="btn btn-soft btn-sm" href="gkd://import?url=${encodeURIComponent(subUrl)}">唤起 GKD</a>` : ""}
          <button class="btn btn-sm" data-act="detail" data-id="${esc(s.id)}">${subUrl ? "多线路 / 测速" : "查看说明"}</button>
          <button class="btn btn-sm ${isFav ? "btn-soft" : ""}" data-act="fav" data-id="${esc(s.id)}">${isFav ? "已收藏" : "收藏"}</button>
          <button class="btn btn-sm ${isCmp ? "btn-soft" : ""}" data-act="cmp" data-id="${esc(s.id)}">${isCmp ? "已对比" : "对比"}</button>
        </div>
      </article>
    `;
  }

  function renderDiscover() {
    const list = filteredSources();
    const countEl = document.getElementById("result-count");
    const available = state.sources.filter(isAvailable).length;
    if (countEl) countEl.textContent = `显示 ${list.length} / ${state.sources.length} 条记录 · 可用导入入口 ${available} 条`;
    const grid = document.getElementById("discover-grid");
    if (!grid) return;
    grid.innerHTML = list.length
      ? list.map(renderSubCard).join("")
      : `<div class="panel" style="grid-column:1/-1">没有找到匹配订阅，请尝试切换分类或清空搜索词。</div>`;
  }

  function renderCombos() {
    const wrap = document.getElementById("combos-grid");
    if (!wrap) return;
    wrap.innerHTML = COMBO_PRESETS.map((c) => {
      const matched = c.ids.map((id) => state.sources.find((s) => s.id === id)).filter(Boolean);
      return `
        <article class="card">
          <div class="card-head">
            <h3 class="card-title">${esc(c.title)}</h3>
            <span class="tag tag-ok">${esc(c.badge)}</span>
          </div>
          <p class="card-desc">${esc(c.desc)}</p>
          <div class="meta-row">
            ${matched.map((m) => `<span class="tag">${esc(m.name)}</span>`).join("")}
          </div>
          <div class="card-actions">
            <button class="btn btn-primary btn-sm" data-combo-copy="${esc(c.id)}">复制整套链接 (${matched.length})</button>
            <button class="btn btn-soft btn-sm" data-combo-fav="${esc(c.id)}">加入收藏夹</button>
          </div>
        </article>
      `;
    }).join("");
  }

  function renderDownloads() {
    const wrap = document.getElementById("downloads-list");
    if (!wrap) return;
    const rels = (state.releases?.releases || []).filter((r) => !r.draft);
    if (!rels.length) {
      wrap.innerHTML = `<div class="panel">暂未加载到 GKD 官方版本数据，请前往 <a href="https://github.com/gkd-kit/gkd/releases" target="_blank" rel="noopener">GitHub Releases</a>。</div>`;
      return;
    }
    wrap.innerHTML = rels.slice(0, 8).map((r) => {
      const apks = (r.assets || []).filter((a) => (a.name || "").endsWith(".apk"));
      return `
        <article class="panel">
          <div class="card-head" style="margin-bottom:8px">
            <div>
              <h3 style="margin:0 0 4px">${esc(r.name || r.tag)}</h3>
              <div class="meta-row">
                <span class="tag ${r.prerelease ? "tag-warn" : "tag-ok"}">${r.prerelease ? "测试版" : "正式版"}</span>
                <span class="tag">发布于 ${esc((r.published_at || "").slice(0, 10))}</span>
              </div>
            </div>
            <a class="btn btn-sm" href="${esc(r.html_url)}" target="_blank" rel="noopener">GitHub ↗</a>
          </div>
          ${r.body ? `<p style="font-size:13px;color:var(--text-muted);white-space:pre-line;max-height:140px;overflow:auto;margin:8px 0 12px">${esc(r.body.slice(0, 600))}</p>` : ""}
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            ${apks.map((a) => {
              const dl = a.browser_download_url || a.url || "";
              const accel = dl.startsWith("https://github.com/") ? `https://ghfast.top/${dl}` : dl;
              return `
                <a class="btn btn-primary btn-sm" href="${esc(dl)}" target="_blank" rel="noopener">下载 ${esc(a.name)}</a>
                <a class="btn btn-soft btn-sm" href="${esc(accel)}" target="_blank" rel="noopener">加速镜像</a>
              `;
            }).join("")}
          </div>
        </article>
      `;
    }).join("");
  }

  function renderCompare() {
    const wrap = document.getElementById("compare-container");
    if (!wrap) return;
    const list = state.sources.filter((s) => state.compare.has(s.id));
    if (!list.length) {
      wrap.innerHTML = `<div class="panel">还没有选择对比订阅。请在「发现订阅」中点击卡片上的「对比」（最多 4 项）。</div>`;
      return;
    }
    wrap.innerHTML = `
      <div class="table-wrap">
        <table>
          <thead>
            <tr><th>维度</th>${list.map((s) => `<th>${esc(s.name)} <button class="btn btn-sm" data-act="cmp" data-id="${esc(s.id)}">移除</button></th>`).join("")}</tr>
          </thead>
          <tbody>
            <tr><td>类型</td>${list.map((s) => `<td>${esc(s.category)}</td>`).join("")}</tr>
            <tr><td>Stars</td>${list.map((s) => `<td>${(getMeta(s.id).stars || 0).toLocaleString()}</td>`).join("")}</tr>
            <tr><td>最近更新</td>${list.map((s) => `<td>${esc((getMeta(s.id).pushed_at || "-").slice(0, 10))}</td>`).join("")}</tr>
            <tr><td>简介</td>${list.map((s) => `<td>${esc(s.summary || "-")}</td>`).join("")}</tr>
            <tr><td>快捷导入</td>${list.map((s) => {
              const sub = bestSubUrl(s);
              return `<td>${sub ? `<button class="btn btn-primary btn-sm" data-act="copy" data-url="${esc(sub)}">复制链接</button>` : "无导入入口"}</td>`;
            }).join("")}</tr>
          </tbody>
        </table>
      </div>
    `;
  }

  function renderFavorites() {
    const grid = document.getElementById("favorites-grid");
    const ta = document.getElementById("fav-export-box");
    const list = state.sources.filter((s) => state.favs.has(s.id));
    if (ta) {
      ta.value = list.filter((s) => bestSubUrl(s)).map((s) => `# ${s.name}\n${bestSubUrl(s)}`).join("\n\n");
    }
    if (!grid) return;
    grid.innerHTML = list.length
      ? list.map(renderSubCard).join("")
      : `<div class="panel" style="grid-column:1/-1">收藏夹为空。点击任意订阅卡片的「收藏」即可保存并批量导出链接。</div>`;
  }

  function renderStatus() {
    const tbody = document.getElementById("status-tbody");
    const summary = document.getElementById("status-summary");
    if (summary) {
      const available = state.sources.filter(isAvailable).length;
      const archiveOnly = state.sources.filter((s) => s.status === "restricted").length;
      summary.textContent = `最近自动巡检：${(state.checkedAt || "-").replace("T", " ").slice(0, 19)} UTC · 可用收录 ${available} 条 · 仅档案记录 ${archiveOnly} 条`;
    }
    if (!tbody) return;
    tbody.innerHTML = state.sources.map((s) => {
      const m = getMeta(s.id);
      const result = state.statusMap.get(s.id) || {};
      const checks = result.checks || [];
      let label = "未检查", cls = "tag-warn";
      if (s.status === "restricted") { label = "仅档案记录"; }
      else if (s.status === "needs_review") { label = "待核验"; }
      else if (checks.length && result.all_checks_ok === true) { label = "正常"; cls = "tag-ok"; }
      else if (checks.length) {
        const failed = checks.filter((c) => !c.ok).length;
        label = failed ? `异常 ${failed}` : "状态未知";
      }
      return `
        <tr>
          <td><strong>${esc(s.name)}</strong></td>
          <td>${esc(s.category_group || s.category || "-")}</td>
          <td><span class="tag ${cls}">${esc(label)}</span></td>
          <td>${(m.stars || 0).toLocaleString()}</td>
          <td>${esc((m.pushed_at || "-").slice(0, 10))}</td>
          <td>${s.repository ? `<a href="${esc(s.repository)}" target="_blank" rel="noopener">仓库 ↗</a>` : "仅档案"}</td>
        </tr>
      `;
    }).join("");
  }

  function openDetail(id) {
    const s = state.sources.find((x) => x.id === id);
    if (!s) return;
    const meta = getMeta(id);
    const modal = document.getElementById("detail-modal");
    const body = document.getElementById("detail-body");
    const urls = s.subscription_urls || [];
    const badge = statusLabel(s);
    const noteText = notesText(s);
    const badges = (s.special_badges || []).map((b) => `<span class="tag">${esc(b)}</span>`).join("");

    body.innerHTML = `
      <div class="card-head" style="margin-bottom:10px">
        <div>
          <h2 style="margin:0 0 4px">${esc(s.name)}</h2>
          <div class="meta-row">
            <span class="tag ${badge.cls}">${esc(badge.text)}</span>
            <span class="tag tag-accent">${esc(s.category || "订阅")}</span>
            ${meta.stars ? `<span class="tag">★ ${meta.stars.toLocaleString()}</span>` : ""}
            ${meta.pushed_at ? `<span class="tag">更新 ${esc(meta.pushed_at.slice(0, 10))}</span>` : ""}
          </div>
        </div>
        <button class="btn btn-sm" id="close-modal">关闭</button>
      </div>
      <p style="margin:8px 0 12px;color:var(--text-muted)">${esc(s.summary || "")}</p>
      ${noteText ? `<p style="margin:0 0 12px;font-size:13.5px"><strong>使用说明：</strong>${esc(noteText)}</p>` : ""}
      ${badges ? `<div class="meta-row" style="margin:0 0 12px">${badges}</div>` : ""}
      <h4 style="margin:12px 0 8px">可用订阅线路</h4>
      ${urls.length ? urls.map((u, idx) => {
        const finalUrl = applyMirror(u.url);
        return `
          <div class="url-item">
            <div style="flex:1;min-width:0">
              <div style="font-size:12.5px;font-weight:600">${esc(u.label || `线路 ${idx + 1}`)}</div>
              <div class="url-text">${esc(finalUrl)}</div>
            </div>
            <div style="display:flex;gap:6px;flex-shrink:0">
              <button class="btn btn-sm" data-ping="${esc(finalUrl)}">测速</button>
              <button class="btn btn-primary btn-sm" data-act="copy" data-url="${esc(finalUrl)}">复制</button>
            </div>
          </div>
        `;
      }).join("") : `<div class="panel" style="margin:0;padding:14px">该条目当前没有可公开导入的订阅入口${s.status === "restricted" ? "（仅档案记录，请遵循作者声明）" : "（待补充核验）"}。</div>`}
      <div style="margin-top:14px;display:flex;gap:8px;flex-wrap:wrap">
        ${bestSubUrl(s) ? `<a class="btn btn-primary btn-sm" href="gkd://import?url=${encodeURIComponent(bestSubUrl(s))}">手机一键唤起 GKD 导入</a>` : ""}
        ${s.repository ? `<a class="btn btn-sm" href="${esc(s.repository)}" target="_blank" rel="noopener">访问 GitHub 仓库 ↗</a>` : ""}
      </div>
    `;
    modal.classList.add("open");
    document.getElementById("close-modal")?.addEventListener("click", () => modal.classList.remove("open"));
  }

  async function pingUrl(url, btn) {
    btn.textContent = "测速中…";
    const t0 = performance.now();
    try {
      await fetch(url, { mode: "no-cors", cache: "no-store" });
      btn.textContent = `${Math.round(performance.now() - t0)} ms`;
    } catch {
      btn.textContent = "超时";
    }
  }

  function renderCurrentView() {
    updateBadges();
    if (state.view === "discover") renderDiscover();
    else if (state.view === "combos") renderCombos();
    else if (state.view === "download") renderDownloads();
    else if (state.view === "compare") renderCompare();
    else if (state.view === "favorites") renderFavorites();
    else if (state.view === "status") renderStatus();
  }

  function buildControls() {
    const cats = ["ALL", ...new Set(state.sources.map((s) => s.category_group).filter(Boolean))];
    const catWrap = document.getElementById("cat-chips");
    if (catWrap) {
      const countFor = (c) => c === "ALL" ? state.sources.length : state.sources.filter((s) => s.category_group === c).length;
      catWrap.innerHTML = cats.map((c) => `
        <button class="chip ${state.category === c ? "active" : ""}" data-cat="${esc(c)}">
          ${c === "ALL" ? `全部 (${countFor(c)})` : `${esc(c)} (${countFor(c)})`}
        </button>
      `).join("");
    }
    const mirrorSel = document.getElementById("mirror-select");
    if (mirrorSel) {
      mirrorSel.innerHTML = MIRRORS.map((m) => `<option value="${m.id}">${m.label}</option>`).join("");
      mirrorSel.value = state.mirror;
    }
  }

  function bindEvents() {
    document.getElementById("theme-toggle")?.addEventListener("click", toggleTheme);
    document.querySelectorAll(".nav-tab").forEach((btn) => btn.addEventListener("click", () => setView(btn.dataset.view)));
    document.getElementById("search-input")?.addEventListener("input", (e) => { state.query = e.target.value; renderDiscover(); });
    document.getElementById("sort-select")?.addEventListener("change", (e) => { state.sort = e.target.value; renderDiscover(); });
    document.getElementById("mirror-select")?.addEventListener("change", (e) => {
      state.mirror = e.target.value;
      showToast(`已切换线路：${MIRRORS.find((m) => m.id === state.mirror)?.label}`);
      renderCurrentView();
    });
    document.getElementById("cat-chips")?.addEventListener("click", (e) => {
      const btn = e.target.closest("[data-cat]");
      if (!btn) return;
      state.category = btn.dataset.cat;
      buildControls();
      renderDiscover();
    });
    document.getElementById("btn-copy-favs")?.addEventListener("click", () => {
      const ta = document.getElementById("fav-export-box");
      if (ta && ta.value.trim()) copyText(ta.value, "已复制收藏订阅清单");
    });
    document.getElementById("btn-clear-favs")?.addEventListener("click", () => {
      state.favs.clear();
      saveSet(STORAGE_FAVS, state.favs);
      renderCurrentView();
      showToast("已清空收藏夹");
    });

    document.body.addEventListener("click", (e) => {
      const pingBtn = e.target.closest("[data-ping]");
      if (pingBtn) { pingUrl(pingBtn.dataset.ping, pingBtn); return; }

      const comboCopy = e.target.closest("[data-combo-copy]");
      if (comboCopy) {
        const c = COMBO_PRESETS.find((x) => x.id === comboCopy.dataset.comboCopy);
        if (c) {
          const urls = c.ids.map((id) => state.sources.find((s) => s.id === id)).filter(Boolean).map(bestSubUrl).filter(Boolean);
          copyText(urls.join("\n"), `已复制「${c.title}」全部 ${urls.length} 条链接`);
        }
        return;
      }
      const comboFav = e.target.closest("[data-combo-fav]");
      if (comboFav) {
        const c = COMBO_PRESETS.find((x) => x.id === comboFav.dataset.comboFav);
        if (c) {
          c.ids.forEach((id) => { if (state.sources.some((s) => s.id === id)) state.favs.add(id); });
          saveSet(STORAGE_FAVS, state.favs);
          updateBadges();
          showToast(`已将「${c.title}」加入收藏夹`);
        }
        return;
      }
      const actBtn = e.target.closest("[data-act]");
      if (!actBtn) return;
      const act = actBtn.dataset.act;
      if (act === "copy") copyText(actBtn.dataset.url, "订阅链接已复制，可直接粘贴到 GKD");
      else if (act === "detail") openDetail(actBtn.dataset.id);
      else if (act === "fav") {
        const id = actBtn.dataset.id;
        if (state.favs.has(id)) state.favs.delete(id); else state.favs.add(id);
        saveSet(STORAGE_FAVS, state.favs);
        renderCurrentView();
      } else if (act === "cmp") {
        const id = actBtn.dataset.id;
        if (state.compare.has(id)) state.compare.delete(id);
        else if (state.compare.size >= 4) { showToast("最多同时对比 4 个订阅"); return; }
        else state.compare.add(id);
        saveSet(STORAGE_COMPARE, state.compare);
        renderCurrentView();
      }
    });

    const modal = document.getElementById("detail-modal");
    modal?.addEventListener("click", (e) => { if (e.target === modal) modal.classList.remove("open"); });
  }

  async function boot() {
    initTheme();
    bindEvents();
    try {
      const [srcRes, stRes, relRes] = await Promise.all([
        fetch("data/sources.json"),
        fetch("status/status.json"),
        fetch("data/gkd-releases.json")
      ]);
      state.sources = await srcRes.json();
      const st = await stRes.json();
      state.checkedAt = st.checked_at || "";
      (st.results || []).forEach((r) => state.statusMap.set(r.id, r));
      state.releases = await relRes.json();

      document.getElementById("metric-total").textContent = String(state.sources.filter(isAvailable).length);
      document.getElementById("metric-gkd").textContent = state.releases?.latest_stable_tag || "-";
      document.getElementById("metric-checked").textContent = (state.checkedAt || "-").slice(0, 10);

      buildControls();
      const initial = (location.hash || "#discover").replace("#", "");
      const valid = ["discover", "combos", "download", "compare", "favorites", "status", "guide"];
      setView(valid.includes(initial) ? initial : "discover");
    } catch (err) {
      showToast("数据加载失败，请刷新重试");
      console.error(err);
    }
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
