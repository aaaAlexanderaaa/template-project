// Role: Central client-side state owner, URL router, scroll-anchored master-detail controller, and view coordinator.
// Out of scope: HTTP/CSRF fetch mechanics (api_client.js), SVG math (diagrams.js/charts.js), and HTML assembly (views.js).
// Anchors: spec=ui.perspective-web, ADR-002, ADR-005, ADR-010, SRC-014, SRC-019, SRC-022, SRC-040

import { escHtml, truncMiddle, t, trStage, trCategory } from "./i18n.js";
import { parseUrlIntoState, syncStateToUrl, captureNavSnapshot, restoreNavSnapshot } from "./url_state.js";
import { fetchContextLazy, fetchDiff, showNotice, postAction } from "./api_client.js";
import { scrollDocToFragment, alignDocSidenotes, resolveDocLinkPath } from "./markdown.js";
import { buildDocDrawerShellHtml, buildDocDrawerResultsHtml } from "./drawer.js";
import { renderOverviewView, renderBoundariesView, renderRoadmapView, renderDocsView } from "./views.js";
import { bindKeyboardAndHover, captureFocusToken, restoreFocusToken, copyTextWithFeedback } from "./interactions.js";

const CAT_ORDER = ["entry", "contract", "guide", "skill", "spec", "design", "decision", "template", "config"];

const uiState = {
  graph: null,
  diff: null,
  staticMode: false,
  defaultLang: "zh",
  lang: "zh",
  view: "overview",
  overviewDiagramIdx: 0,
  readyDisclosureOpen: false,
  boundarySubMode: "matrix",
  boundaryDomain: "",
  boundaryOnlyIssues: false,
  roadmapSubMode: "tasks",
  roadmapState: "",
  roadmapArchived: false,
  roadmapSwimlane: false,
  selectedDocPath: "",
  docDrawerOpen: false,
  docDrawerTouched: false,
  docDrawerTab: "tree",
  docQuery: "",
  docCategory: "all",
  expandedKey: "",
  collapsedGroups: new Set(),
  contextCache: {},
  blockerDrafts: {},
  blockerChoices: {},
  diffBase: "",
  jumpHistory: [],
  noticeMsg: "",
  loadError: "",
  diffError: "",
  _statusRight: "",
  isRefreshing: false,
};

function syncTopbarAndChrome(statusLeft, statusRight) {
  const lang = uiState.lang, p = uiState.graph?.project || {};
  const archetype = uiState.view === "docs" ? "reading" : (uiState.view === "overview" ? "orientation" : "management");
  document.body.dataset.archetype = archetype;
  document.body.classList?.toggle("doc-drawer-open", Boolean(uiState.view === "docs" && uiState.docDrawerOpen));

  document.getElementById("brand-title").textContent = p.name || t(lang, "brandFallback");
  document.getElementById("brand-meta").textContent = `${trStage(lang, p.stage)} · ${uiState.staticMode ? t(lang, "statusStatic") : t(lang, "statusLive")}`;

  document.getElementById("view-tabs")?.setAttribute("aria-label", t(lang, "ariaSwitchView"));
  document.getElementById("btn-more")?.setAttribute("aria-label", t(lang, "ariaMoreActions"));
  const viewSelect = document.getElementById("view-select");
  viewSelect?.setAttribute("aria-label", t(lang, "ariaSwitchView"));
  [["overview", "tab-overview", "tabOverview"], ["boundaries", "tab-boundaries", "tabBoundaries"], ["roadmap", "tab-roadmap", "tabRoadmap"], ["docs", "tab-docs", "tabDocs"]].forEach(([vId, elId, key], idx) => {
    const label = t(lang, key), btn = document.getElementById(elId), active = uiState.view === vId;
    if (btn) {
      btn.textContent = label;
      btn.dataset.label = label;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", String(active));
      btn.setAttribute("tabindex", active ? "0" : "-1");
    }
    if (viewSelect?.options[idx]) {
      viewSelect.options[idx].textContent = label;
      viewSelect.options[idx].selected = active;
    }
  });

  const drawerBtn = document.getElementById("btn-doc-drawer"), isDocs = uiState.view === "docs";
  drawerBtn.textContent = uiState.docDrawerOpen && isDocs ? t(lang, "btnCloseDrawer") : t(lang, "btnDocDrawer");
  drawerBtn.setAttribute("aria-expanded", String(Boolean(uiState.docDrawerOpen && isDocs)));
  drawerBtn.disabled = false;
  drawerBtn.title = isDocs ? "" : t(lang, "docDrawerOnlyDocsTip");

  const runBtn = document.getElementById("btn-run-tests"), markBtn = document.getElementById("btn-mark-reviewed");
  runBtn.textContent = t(lang, "btnRunTests");
  markBtn.textContent = t(lang, "btnMarkReviewed");
  for (const btn of [runBtn, markBtn]) {
    btn.disabled = uiState.staticMode || uiState.isRefreshing;
    btn.title = uiState.staticMode ? t(lang, "staticReadonlyTip") : "";
  }
  document.getElementById("btn-lang").textContent = lang === "zh" ? "EN" : "中文";

  const statusbar = document.getElementById("statusbar");
  statusbar.hidden = archetype !== "management";
  uiState._statusRight = statusRight || "";
  if (archetype === "management") {
    document.getElementById("status-counts").textContent = statusLeft || "";
    document.getElementById("status-telemetry").textContent = uiState.noticeMsg || statusRight || "";
  }

  const jumpBtn = document.getElementById("jump-back-btn");
  const prevSnap = uiState.jumpHistory[uiState.jumpHistory.length - 1];
  const sameOrigin = prevSnap && prevSnap.view === uiState.view && (prevSnap.view !== "docs" || prevSnap.selectedDocPath === uiState.selectedDocPath);
  if (prevSnap && !sameOrigin) {
    jumpBtn.textContent = `← ${t(lang, "btnJumpBack")} ${truncMiddle(prevSnap.label, 12, 8)}`;
    jumpBtn.hidden = false;
  } else jumpBtn.hidden = true;
}

function renderMorePopover() {
  const lang = uiState.lang, menu = document.getElementById("more-menu");
  const roAttr = uiState.staticMode || uiState.isRefreshing ? " disabled" : "";
  menu.innerHTML = `
    <button type="button" role="menuitem" class="top-btn popover-item" data-action="run-tests"${roAttr}>${escHtml(t(lang, "btnRunTests"))}</button>
    <button type="button" role="menuitem" class="top-btn popover-item" data-action="mark-reviewed"${roAttr}>${escHtml(t(lang, "btnMarkReviewed"))}</button>
    <button type="button" role="menuitem" class="top-btn popover-item" data-action="toggle-lang">${escHtml(lang === "zh" ? "Switch to EN" : "切换中文")}</button>`;
}

function renderDocDrawerResults() {
  const resEl = document.getElementById("drawer-doc-results");
  if (!resEl || !uiState.graph) return;
  const prevTop = resEl.scrollTop;
  const { html, notesCount } = buildDocDrawerResultsHtml(uiState.graph, uiState);
  resEl.innerHTML = html;
  resEl.scrollTop = prevTop;
  const notesBtn = document.querySelector('#doc-drawer [data-dtab="notes"]');
  if (notesBtn) notesBtn.textContent = `${t(uiState.lang, "docDrawerNotes")} (${notesCount})`;
  const filterWrap = document.getElementById("drawer-filter-wrap");
  if (filterWrap) filterWrap.hidden = uiState.docDrawerTab === "notes";
}

function renderDocDrawerHtml() {
  const drawer = document.getElementById("doc-drawer");
  const showDrawer = uiState.view === "docs" && uiState.docDrawerOpen;
  drawer.hidden = !showDrawer;
  drawer.setAttribute("aria-label", t(uiState.lang, "ariaDocDrawer"));
  if (!showDrawer || !uiState.graph) return;
  const lang = uiState.lang, docs = uiState.graph.repo_docs || [];
  if (drawer.dataset.shellLang !== lang) {
    drawer.innerHTML = buildDocDrawerShellHtml(lang);
    drawer.dataset.shellLang = lang;
  }
  const qMap = { tree: "docDrawerTree", search: "docDrawerSearch" };
  drawer.querySelectorAll("[data-dtab]").forEach((btn) => {
    const k = btn.dataset.dtab, active = uiState.docDrawerTab === k;
    if (qMap[k]) btn.textContent = t(lang, qMap[k]);
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-pressed", String(active));
  });
  const closeBtn = drawer.querySelector('[data-action="close-doc-drawer"]');
  if (closeBtn) closeBtn.textContent = t(lang, "drawerClose");
  const searchEl = document.getElementById("drawer-doc-search");
  if (searchEl) {
    searchEl.placeholder = t(lang, "docSearchPlaceholder");
    if (document.activeElement !== searchEl && searchEl.value !== uiState.docQuery) searchEl.value = uiState.docQuery;
  }
  const catSel = document.getElementById("drawer-cat-select"), sig = `${lang}:${docs.length}`;
  if (catSel && catSel.dataset.sig !== sig) {
    catSel.dataset.sig = sig;
    catSel.innerHTML = `<option value="all">${escHtml(t(lang, "allCategories"))} (${docs.length})</option>` + CAT_ORDER.map((c) => {
      const n = docs.filter((d) => d.category === c).length;
      return n ? `<option value="${c}">${escHtml(trCategory(lang, c))} (${n})</option>` : "";
    }).join("");
  }
  if (catSel && catSel.value !== uiState.docCategory) catSel.value = uiState.docCategory;
  renderDocDrawerResults();
}

function renderActiveView({ urlMode = "replace", fragment = "" } = {}) {
  for (const k of ["overview", "boundaries", "roadmap", "docs"]) document.getElementById(`view-${k}`).hidden = k !== uiState.view;
  const panel = document.getElementById(`view-${uiState.view}`);
  if (!uiState.graph) {
    const body = uiState.loadError
      ? `<div class="orient-shell"><div class="platter"><div class="empty-state"><strong>${escHtml(t(uiState.lang, "loadErrorTitle"))}</strong><div>${escHtml(uiState.loadError)}</div><button type="button" class="btn-primary" data-action="retry-load">${escHtml(t(uiState.lang, "retryBtn"))}</button></div></div></div>`
      : `<div class="orient-shell"><div class="platter"><div class="empty-state">${escHtml(t(uiState.lang, "loadingGraphNote"))}</div></div></div>`;
    panel.innerHTML = body;
    syncTopbarAndChrome("", "");
    return;
  }
  const g = uiState.graph;
  if (!uiState.selectedDocPath && g.repo_docs?.length) uiState.selectedDocPath = g.repo_docs[0].path;

  const subKey = `${uiState.view}:${uiState.view === "boundaries" ? uiState.boundarySubMode : (uiState.view === "roadmap" ? uiState.roadmapSubMode : "")}`;
  const sameView = uiState._lastView === uiState.view;
  const sameSurface = uiState._lastSurface === subKey;
  uiState._lastView = uiState.view;
  uiState._lastSurface = subKey;
  const focusTok = sameView ? captureFocusToken(panel) : null;
  const prevWinY = window.scrollY || 0, prevBndTop = document.getElementById("boundaries-scroll")?.scrollTop || 0, prevRmTop = document.getElementById("roadmap-scroll")?.scrollTop || 0;

  const out = uiState.view === "overview" ? renderOverviewView(g, uiState) : (uiState.view === "boundaries" ? renderBoundariesView(g, uiState) : (uiState.view === "roadmap" ? renderRoadmapView(g, uiState) : renderDocsView(g, uiState)));
  panel.innerHTML = out.html;
  syncTopbarAndChrome(out.statusLeft, out.statusRight);
  renderMorePopover();
  renderDocDrawerHtml();
  bindScrollBreadcrumb();
  if (sameSurface) {
    const bnd = document.getElementById("boundaries-scroll"), rm = document.getElementById("roadmap-scroll");
    if (bnd) bnd.scrollTop = prevBndTop;
    if (rm) rm.scrollTop = prevRmTop;
    if ((uiState.view === "docs" || uiState.view === "overview") && prevWinY) window.scrollTo(0, prevWinY);
  }
  if (sameView) restoreFocusToken(panel, focusTok);
  alignDocSidenotes(uiState.view === "docs");
  if (urlMode !== "none") syncStateToUrl(uiState, uiState.defaultLang, urlMode === "push", fragment);
}

function bindScrollBreadcrumb() {
  const scroller = document.getElementById("roadmap-scroll"), stickyEl = document.getElementById("roadmap-sticky-parent");
  if (!scroller || !stickyEl) return;
  scroller.addEventListener("scroll", () => {
    const theadH = scroller.querySelector(".data-table thead")?.getBoundingClientRect().height || 0;
    const barBottom = stickyEl.getBoundingClientRect().bottom + theadH + 4;
    let current = "";
    for (const r of scroller.querySelectorAll("tr[data-parent-path]")) {
      if (r.getBoundingClientRect().top <= barBottom) current = r.dataset.parentPath || "";
      else break;
    }
    if (current) stickyEl.textContent = `${t(uiState.lang, "parentPathPrefix")}${current}`;
  }, { passive: true });
}

function pushNavOrigin() {
  const docs = uiState.graph?.repo_docs || [];
  const curLabel = uiState.view === "docs" ? (docs.find((d) => d.path === uiState.selectedDocPath)?.title || uiState.selectedDocPath) : t(uiState.lang, { overview: "tabOverview", boundaries: "tabBoundaries", roadmap: "tabRoadmap", docs: "tabDocs" }[uiState.view] || "tabOverview");
  uiState.jumpHistory.push(captureNavSnapshot(uiState, curLabel));
}

function switchView(nextView, pushUrl = true) {
  if (!nextView) return;
  uiState.noticeMsg = "";
  while (uiState.jumpHistory.length && uiState.jumpHistory[uiState.jumpHistory.length - 1].view === nextView) uiState.jumpHistory.pop();
  uiState.view = nextView;
  if (nextView === "docs" && !uiState.docDrawerTouched && typeof window.innerWidth === "number" && window.innerWidth >= 1280) uiState.docDrawerOpen = true;
  renderActiveView({ urlMode: pushUrl ? "push" : "replace" });
}

function jumpToDoc(targetPath, fragment = "", recordHistory = true) {
  const hit = (uiState.graph?.repo_docs || []).find((d) => d.path === targetPath);
  if (!hit) return;
  if (recordHistory && (uiState.view !== "docs" || (uiState.selectedDocPath && uiState.selectedDocPath !== hit.path))) pushNavOrigin();
  uiState.selectedDocPath = hit.path;
  uiState.view = "docs";
  if (!uiState.docDrawerTouched && typeof window.innerWidth === "number" && window.innerWidth >= 1280) uiState.docDrawerOpen = true;
  renderActiveView({ urlMode: "push", fragment });
  if (fragment) scrollDocToFragment(fragment);
  else window.scrollTo?.({ top: 0 });
}

function scrollSelectedRowIntoView() {
  if (!uiState.expandedKey) return;
  const esc = window.CSS?.escape ? window.CSS.escape(uiState.expandedKey) : uiState.expandedKey.replace(/"/g, '\\"');
  document.querySelector(`#view-${uiState.view} tr[data-expand-key="${esc}"]`)?.scrollIntoView?.({ block: "nearest" });
}

function loadContext(q) {
  fetchContextLazy(uiState, q, (loadedQ) => {
    const activeRow = document.querySelector(`#view-${uiState.view} tr[data-expanded="true"]`);
    if (activeRow?.dataset?.contextQ === loadedQ) renderActiveView({ urlMode: "none" });
  });
}

function runPost(url, body, onSuccess, inlineErrId = "") {
  return postAction(uiState, url, body, { onRender: () => renderActiveView({ urlMode: "none" }), onSuccess, inlineErrId });
}

function bindEvents() {
  document.getElementById("view-select").addEventListener("change", (e) => switchView(e.target.value, true));
  document.addEventListener("toggle", (e) => { if (e.target?.id === "ready-disclosure") uiState.readyDisclosureOpen = e.target.open; }, true);
  document.addEventListener("change", async (e) => {
    if (e.target.dataset?.blockerTask) {
      const tid = e.target.dataset.blockerTask, pfx = e.target.closest(".inspector-pane") ? "insp" : "inline";
      uiState.blockerChoices[tid] = e.target.value;
      const errEl = document.getElementById(`${pfx}-err-${tid}`); if (errEl) errEl.hidden = true;
    } else if (e.target.id === "boundary-domain-select") { uiState.boundaryDomain = e.target.value; renderActiveView(); }
    else if (e.target.id === "drawer-cat-select") { uiState.docCategory = e.target.value; renderDocDrawerResults(); }
    else if (e.target.id === "chk-archived") { uiState.roadmapArchived = e.target.checked; renderActiveView(); }
    else if (e.target.id === "diff-base-select") { uiState.diffBase = e.target.value; await fetchDiff(uiState); renderActiveView(); }
  });
  document.addEventListener("input", (e) => {
    if (e.target.id === "drawer-doc-search") { uiState.docQuery = e.target.value; renderDocDrawerResults(); }
    else if (e.target.dataset?.blockerDraft) {
      const tid = e.target.dataset.blockerDraft, pfx = e.target.closest(".inspector-pane") ? "insp" : "inline";
      uiState.blockerDrafts[tid] = e.target.value;
      const errEl = document.getElementById(`${pfx}-err-${tid}`); if (errEl) errEl.hidden = true;
    }
  });
  document.addEventListener("click", async (e) => {
    const moreMenu = document.getElementById("more-menu");
    if (!e.target.closest(".more-wrap") && moreMenu && !moreMenu.hidden) { moreMenu.hidden = true; document.getElementById("btn-more")?.setAttribute("aria-expanded", "false"); }
    if (uiState.docDrawerOpen && typeof window.innerWidth === "number" && window.innerWidth < 1280 && !e.target.closest("#doc-drawer, #btn-doc-drawer")) {
      uiState.docDrawerOpen = false; uiState.docDrawerTouched = true; renderActiveView({ urlMode: "none" });
    }
    const copyEl = e.target.closest("[data-copy-text]");
    if (copyEl) { await copyTextWithFeedback(copyEl, t(uiState.lang, "copiedBtn"), t(uiState.lang, "copyBtn")); return; }
    const tabBtn = e.target.closest("[data-view]");
    if (tabBtn) { switchView(tabBtn.dataset.view, true); return; }
    const actionEl = e.target.closest("[data-action]");
    if (actionEl) {
      const act = actionEl.dataset.action, fromMore = Boolean(actionEl.closest("#more-menu"));
      if (act !== "toggle-more" && moreMenu && !moreMenu.hidden) { moreMenu.hidden = true; document.getElementById("btn-more")?.setAttribute("aria-expanded", "false"); }
      if (act === "retry-load") { await loadGraphData(); }
      else if (act === "retry-diff") { await fetchDiff(uiState); renderActiveView({ urlMode: "none" }); }
      else if (act === "toggle-lang") { uiState.lang = uiState.lang === "zh" ? "en" : "zh"; renderActiveView(); }
      else if (act === "toggle-doc-drawer") {
        uiState.docDrawerTouched = true;
        const switched = uiState.view !== "docs";
        if (switched) { pushNavOrigin(); uiState.view = "docs"; uiState.docDrawerOpen = true; }
        else uiState.docDrawerOpen = !uiState.docDrawerOpen;
        renderActiveView({ urlMode: switched ? "push" : "replace" });
        if (uiState.docDrawerOpen) document.querySelector("#doc-drawer button, #doc-drawer input")?.focus?.();
      } else if (act === "close-doc-drawer") { uiState.docDrawerOpen = false; uiState.docDrawerTouched = true; renderActiveView({ urlMode: "none" }); document.getElementById("btn-doc-drawer")?.focus?.(); }
      else if (act === "toggle-more") {
        moreMenu.hidden = !moreMenu.hidden;
        actionEl.setAttribute("aria-expanded", String(!moreMenu.hidden));
        if (!moreMenu.hidden) moreMenu.querySelector("button:not(:disabled)")?.focus?.();
      } else if (act === "toggle-only-issues") { uiState.boundaryOnlyIssues = !uiState.boundaryOnlyIssues; renderActiveView(); }
      else if (act === "toggle-swimlane") { uiState.roadmapSwimlane = !uiState.roadmapSwimlane; renderActiveView(); }
      else if (act === "run-tests") { await runPost("/api/tests/run", {}, (out) => { const code = out?.result?.exit_code ?? out?.exit_code ?? (out?.ok ? 0 : 1); showNotice(uiState, code === 0 ? t(uiState.lang, "testPassed") : t(uiState.lang, "testFailed"), code === 0); }); }
      else if (act === "mark-reviewed") { if (typeof window.confirm === "function" && !window.confirm(t(uiState.lang, "confirmMarkReviewed"))) return; await runPost("/api/review/mark", {}, () => showNotice(uiState, t(uiState.lang, "btnMarkReviewed"), true)); }
      if (fromMore) document.getElementById("btn-more")?.focus?.();
      return;
    }
    if (e.target.closest("[data-scroll-blocked]")) {
      const blk = document.getElementById("overview-blocked-section");
      blk?.scrollIntoView?.({ behavior: "smooth", block: "start" });
      blk?.querySelector("tr[data-expand-key]")?.focus?.();
      return;
    }
    if (e.target.closest("[data-open-diff]")) { pushNavOrigin(); uiState.view = "roadmap"; uiState.roadmapSubMode = "diff"; renderActiveView({ urlMode: "push" }); return; }
    if (e.target.closest("[data-clear-filters]")) { uiState.boundaryDomain = ""; uiState.boundaryOnlyIssues = false; uiState.roadmapState = ""; uiState.expandedKey = ""; renderActiveView(); return; }
    const bmodeEl = e.target.closest("[data-bmode]");
    if (bmodeEl) { uiState.noticeMsg = ""; uiState.boundarySubMode = bmodeEl.dataset.bmode; uiState.expandedKey = ""; renderActiveView({ urlMode: "push" }); return; }
    const rmodeEl = e.target.closest("[data-rmode]");
    if (rmodeEl) { uiState.noticeMsg = ""; uiState.roadmapSubMode = rmodeEl.dataset.rmode; uiState.expandedKey = ""; renderActiveView({ urlMode: "push" }); return; }
    const rstateEl = e.target.closest("[data-rstate]");
    if (rstateEl) { uiState.roadmapState = rstateEl.dataset.rstate; renderActiveView(); return; }
    const dtabEl = e.target.closest("[data-dtab]");
    if (dtabEl) { uiState.docDrawerTab = dtabEl.dataset.dtab; renderDocDrawerHtml(); return; }
    const diagEl = e.target.closest("[data-diagram-idx]");
    if (diagEl) { uiState.overviewDiagramIdx = Number(diagEl.dataset.diagramIdx || 0); renderActiveView(); return; }
    const zoomEl = e.target.closest("[data-zoom-domain]");
    if (zoomEl) { uiState.boundaryDomain = zoomEl.dataset.zoomDomain; uiState.view = "boundaries"; uiState.boundarySubMode = "map"; renderActiveView({ urlMode: "push" }); return; }
    const domEl = e.target.closest("[data-open-domain]");
    if (domEl) { pushNavOrigin(); uiState.view = "boundaries"; uiState.boundarySubMode = "matrix"; uiState.boundaryDomain = domEl.dataset.openDomain || ""; uiState.expandedKey = ""; renderActiveView({ urlMode: "push" }); return; }
    const grpEl = e.target.closest("[data-toggle-group]");
    if (grpEl) { const gid = grpEl.dataset.toggleGroup; if (uiState.collapsedGroups.has(gid)) uiState.collapsedGroups.delete(gid); else uiState.collapsedGroups.add(gid); renderActiveView({ urlMode: "none" }); return; }
    const approveEl = e.target.closest("[data-approve-task]");
    if (approveEl) { const aid = approveEl.dataset.approveTask, pfx = approveEl.closest(".inspector-pane") ? "insp" : "inline"; await runPost("/api/tasks/approve", { task_id: aid }, () => showNotice(uiState, t(uiState.lang, "btnApproveInline"), true), `${pfx}-err-${aid}`); return; }
    const blockerEl = e.target.closest("[data-submit-blocker]");
    if (blockerEl) {
      const tid = blockerEl.dataset.submitBlocker, pfx = blockerEl.closest(".inspector-pane") ? "insp" : "inline";
      const picked = uiState.blockerChoices[tid] || document.querySelector(`input[name="${pfx}-blocker-${tid}"]:checked`)?.value || "";
      const custom = (uiState.blockerDrafts[tid] ?? document.getElementById(`${pfx}-custom-${tid}`)?.value ?? "").trim();
      const resolution = custom || picked;
      if (!resolution) {
        showNotice(uiState, t(uiState.lang, "blockerPickRequired"), false, `${pfx}-err-${tid}`);
        (document.querySelector(`input[name="${pfx}-blocker-${tid}"]`) || document.getElementById(`${pfx}-custom-${tid}`))?.focus?.();
        return;
      }
      await runPost("/api/tasks/resolve-blocker", { task_id: tid, resolution }, () => { delete uiState.blockerDrafts[tid]; delete uiState.blockerChoices[tid]; showNotice(uiState, t(uiState.lang, "btnSubmitBlocker"), true); }, `${pfx}-err-${tid}`);
      return;
    }
    const selDoc = e.target.closest("[data-select-doc]");
    if (selDoc) {
      if (typeof window.innerWidth === "number" && window.innerWidth < 1280) { uiState.docDrawerOpen = false; uiState.docDrawerTouched = true; }
      jumpToDoc(selDoc.dataset.selectDoc, "", false);
      if (!uiState.docDrawerOpen) document.getElementById("btn-doc-drawer")?.focus?.();
      return;
    }
    const jumpDoc = e.target.closest("[data-jump-doc]");
    if (jumpDoc) { jumpToDoc(jumpDoc.dataset.jumpDoc, "", true); return; }
    const linkEl = e.target.closest("[data-doc-link]");
    if (linkEl) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button === 1) return;
      e.preventDefault();
      const rawHref = String(linkEl.dataset.docLink || ""), fragment = rawHref.includes("#") ? rawHref.split("#").slice(1).join("#") : "";
      const target = resolveDocLinkPath(linkEl.dataset.baseDoc || uiState.selectedDocPath, rawHref);
      const hit = (uiState.graph?.repo_docs || []).find((d) => d.path === target || d.path === `${target}/README.md`);
      if (hit) { jumpToDoc(hit.path, fragment, true); return; }
      const modEntry = Object.entries(uiState.graph?.capsules || {}).find(([, cap]) => (cap.telemetry?.files || []).some((f) => f.path === target));
      if (modEntry) {
        pushNavOrigin();
        uiState.view = "boundaries"; uiState.boundarySubMode = "matrix"; uiState.boundaryDomain = ""; uiState.boundaryOnlyIssues = false; uiState.expandedKey = `bnd-mod::${modEntry[0]}`;
        renderActiveView({ urlMode: "push" }); scrollSelectedRowIntoView(); loadContext(modEntry[0]); return;
      }
      showNotice(uiState, `${t(uiState.lang, "docMissingLink")} ${target}`, false); return;
    }
    const hashLink = e.target.closest('.md-prose a[href^="#"]');
    if (hashLink && !hashLink.dataset.docLink) { e.preventDefault(); const fg = hashLink.getAttribute("href").slice(1); syncStateToUrl(uiState, uiState.defaultLang, false, fg); scrollDocToFragment(fg); return; }
    if (e.target.closest("#jump-back-btn") && uiState.jumpHistory.length) {
      const snap = uiState.jumpHistory.pop();
      restoreNavSnapshot(uiState, snap);
      renderActiveView({ urlMode: "push" });
      const bnd = document.getElementById("boundaries-scroll"), rm = document.getElementById("roadmap-scroll");
      if (bnd) bnd.scrollTop = snap.bndScroll || 0;
      if (rm) rm.scrollTop = snap.rmScroll || 0;
      window.scrollTo?.({ top: snap.winY || 0 });
      return;
    }
    const secEl = e.target.closest("[data-jump-sec]");
    if (secEl) {
      if (secEl.closest("#doc-drawer") && typeof window.innerWidth === "number" && window.innerWidth < 1280) {
        uiState.docDrawerOpen = false; uiState.docDrawerTouched = true; renderActiveView({ urlMode: "none" });
      }
      syncStateToUrl(uiState, uiState.defaultLang, false, secEl.dataset.jumpSec);
      scrollDocToFragment(secEl.dataset.jumpSec);
      return;
    }
    const noteEl = e.target.closest(".sidenote-item[data-anchor-sec]");
    if (noteEl && !e.target.closest("button,a")) { scrollDocToFragment(noteEl.dataset.anchorSec); return; }
    if (e.target.closest("[data-jump-done-tasks]")) { pushNavOrigin(); uiState.view = "roadmap"; uiState.roadmapSubMode = "tasks"; uiState.roadmapState = "done"; uiState.roadmapArchived = true; uiState.expandedKey = ""; renderActiveView({ urlMode: "push" }); return; }
    const trEl = e.target.closest("[data-jump-trace],[data-open-trace]");
    if (trEl) { pushNavOrigin(); uiState.view = "roadmap"; uiState.roadmapSubMode = "trace"; uiState.expandedKey = `rm-tr::${trEl.dataset.jumpTrace || trEl.dataset.openTrace}`; renderActiveView({ urlMode: "push" }); scrollSelectedRowIntoView(); return; }
    const modEl = e.target.closest("[data-open-module]");
    if (modEl) { const mid = modEl.dataset.openModule; pushNavOrigin(); uiState.boundaryDomain = ""; uiState.boundaryOnlyIssues = false; uiState.view = "boundaries"; uiState.boundarySubMode = "matrix"; uiState.expandedKey = `bnd-mod::${mid}`; renderActiveView({ urlMode: "push" }); scrollSelectedRowIntoView(); loadContext(mid); return; }
    const expRow = e.target.closest("[data-expand-key]");
    if (expRow) toggleExpandRow(expRow);
  });

  function toggleExpandRow(expRow, restoreFocus = false, forceSelect = false) {
    const k = expRow.dataset.expandKey;
    const prevTop = expRow.getBoundingClientRect().top;
    const scroller = expRow.closest(".platter-scroll");
    uiState.expandedKey = (!forceSelect && uiState.expandedKey === k) ? "" : k;
    renderActiveView();
    const esc = window.CSS?.escape ? window.CSS.escape(k) : k.replace(/"/g, '\\"');
    const nextRow = document.querySelector(`#view-${uiState.view} tr[data-expand-key="${esc}"]`);
    if (nextRow) {
      const delta = nextRow.getBoundingClientRect().top - prevTop;
      if (Math.abs(delta) > 2) {
        if (scroller) scroller.scrollTop += delta;
        else window.scrollBy?.(0, delta);
      }
      if (restoreFocus) nextRow.focus();
    }
    if (uiState.expandedKey === k && expRow.dataset.contextQ) loadContext(expRow.dataset.contextQ);
  }

  bindKeyboardAndHover(uiState, { renderActiveView, toggleExpandRow, switchView });
  window.addEventListener("popstate", async () => {
    const prevDiffBase = uiState.diffBase;
    const defDoc = uiState.graph?.repo_docs?.[0]?.path || "";
    const frag = parseUrlIntoState(uiState, uiState.defaultLang, defDoc);
    if (uiState.diffBase !== prevDiffBase && !uiState.staticMode) await fetchDiff(uiState);
    renderActiveView({ urlMode: "none" });
    if (frag && uiState.view === "docs") scrollDocToFragment(frag);
    else if (uiState.expandedKey) {
      scrollSelectedRowIntoView();
      const esc = window.CSS?.escape ? window.CSS.escape(uiState.expandedKey) : uiState.expandedKey.replace(/"/g, '\\"');
      const hit = document.querySelector(`tr[data-expand-key="${esc}"]`);
      if (hit?.dataset?.contextQ) loadContext(hit.dataset.contextQ);
    }
  });
  window.addEventListener("resize", () => { if (uiState.view === "docs") alignDocSidenotes(true); });
}

async function loadGraphData() {
  uiState.loadError = "";
  renderActiveView({ urlMode: "none" });
  const applyLang = (g) => (String(g?.project?.web_default_lang || g?.project?.language || "zh").startsWith("en") ? "en" : "zh");
  const isStatic = Boolean(window.__PERSPECTIVE_DATA__);
  uiState.staticMode = isStatic;
  try {
    if (isStatic) uiState.graph = window.__PERSPECTIVE_DATA__;
    else {
      const res = await fetch("/api/graph");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      uiState.graph = await res.json();
    }
    uiState.defaultLang = applyLang(uiState.graph);
    const initFrag = parseUrlIntoState(uiState, uiState.defaultLang, uiState.graph?.repo_docs?.[0]?.path || "");
    uiState.diff = uiState.graph?.initial_diff || null;
    if (!isStatic) await fetchDiff(uiState);
    renderActiveView({ urlMode: "none" });
    if (initFrag && uiState.view === "docs") scrollDocToFragment(initFrag);
    else if (uiState.expandedKey) {
      scrollSelectedRowIntoView();
      const esc = window.CSS?.escape ? window.CSS.escape(uiState.expandedKey) : uiState.expandedKey.replace(/"/g, '\\"');
      const hit = document.querySelector(`tr[data-expand-key="${esc}"]`);
      if (hit?.dataset?.contextQ) loadContext(hit.dataset.contextQ);
    }
  } catch (err) {
    uiState.loadError = err?.message || String(err);
    renderActiveView({ urlMode: "none" });
  }
}

bindEvents();
loadGraphData();
