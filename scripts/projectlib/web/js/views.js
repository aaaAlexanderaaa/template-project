// Role: Pure view renderers for Overview (newcomer-first), Boundaries & Roadmap (master-detail + inline bars), and Docs.
// Out of scope: Network IO, browser event listeners (app.js), and direct SVG layout algorithms (charts.js/diagrams.js).
// Anchors: spec=ui.perspective-web, docs/design/DESIGN.md, SRC-014, SRC-016, SRC-017, SRC-040

import { escHtml, fmtInline, stripTicks, truncMiddle, fmtNum, fmtStatusCount, renderPropBar, t, trStage, trTaskState, trHumanCheck, trCategory, trSeverity, trRuleId } from "./i18n.js";
import { renderMermaidSvg } from "./diagrams.js";
import { renderTimelineSvg, renderDomainMapSvg, renderModuleMapSvg } from "./charts.js";
import { buildContextPackHtml, renderDocContentAndSidenotes, taskPackFromGraph, inboxPackFromGraph, renderArchitectureDigestHtml, extractArchitectureHighlights } from "./drawer.js";
import { renderRoadmapTraceHtml, renderRoadmapDiffHtml } from "./roadmap_panels.js";

function _colHintHtml(lang, midKey, narrowKey) {
  const midTxt = midKey ? `<span class="col-hidden-note col-hint-mid">${escHtml(t(lang, midKey))}</span>` : "";
  const narrowTxt = narrowKey ? `<span class="col-hidden-note col-hint-narrow">${escHtml(t(lang, narrowKey))}</span>` : "";
  return `${midTxt}${narrowTxt}`;
}

function _treeGuides(depth) {
  let out = "";
  for (let i = 1; i <= depth; i += 1) out += `<span class="tree-guide tree-guide-${i}" aria-hidden="true"></span>`;
  return out;
}

function _splitSig(isExp) {
  return `<span class="row-sig sig-inline" aria-hidden="true">${isExp ? "▾" : "▸"}</span><span class="row-sig sig-split" aria-hidden="true">${isExp ? "›" : "▸"}</span>`;
}

function _renderInboxTable(items, kind, graph, uiState, canMutate) {
  const lang = uiState.lang;
  const rows = items.map((item) => {
    const key = `ov-act::${item.task_id}`;
    const isExp = uiState.expandedKey === key;
    const dotCls = kind === "blocked" ? "dot-err" : "dot-warn";
    const statusTxt = trTaskState(lang, kind === "blocked" ? "blocked" : "ready_for_check");
    const pack = uiState.contextCache[item.task_id] || inboxPackFromGraph(graph, item, kind === "blocked");
    const expRow = isExp ? `<tr class="inline-expand-row"><td colspan="4">${buildContextPackHtml(pack, graph, lang, canMutate, uiState)}</td></tr>` : "";
    return `<tr class="data-row" tabindex="0" aria-expanded="${isExp}" data-expand-key="${escHtml(key)}" data-context-q="${escHtml(item.task_id)}" data-expanded="${isExp}">
      <td><span class="row-sig" aria-hidden="true">${isExp ? "▾" : "▸"}</span><strong>${escHtml(item.task_id)}</strong> · ${escHtml(item.domain_name)}<div class="row-sub">${fmtInline(kind === "blocked" ? item.blocker_question : item.title)}</div></td>
      <td class="num"><span class="status-label"><span class="status-dot ${dotCls}"></span>${escHtml(statusTxt)}</span></td>
      <td class="col-pri-2 num">${escHtml(item.source_id || "-")}</td>
      <td class="col-pri-3 num">${escHtml(item.module_id || "-")}</td>
    </tr>${expRow}`;
  }).join("");
  return `<table class="data-table"><thead><tr>
    <th>${escHtml(t(lang, "colTaskItem"))}${_colHintHtml(lang, "colHiddenMid1", "colHiddenNarrow2")}</th>
    <th>${escHtml(t(lang, "colTaskState"))}</th>
    <th class="col-pri-2">${escHtml(t(lang, "colTaskSources"))}</th>
    <th class="col-pri-3">${escHtml(t(lang, "colModName"))}</th>
  </tr></thead><tbody>${rows}</tbody></table>`;
}

export function renderOverviewView(graph, uiState) {
  const lang = uiState.lang;
  const p = graph.project || {};
  const rev = graph.review || {};
  const canMutate = !uiState.staticMode && !uiState.isRefreshing;
  const blocked = graph.blocked_inbox || [];
  const ready = graph.ready_inbox || [];

  const alerts = [];
  if (blocked.length) {
    alerts.push(`<div class="alert-strip alert-strip-err">
      <span class="status-label"><span class="status-dot dot-err"></span><span>${escHtml(t(lang, "blockedAlertPrefix"))}<strong>${escHtml(fmtNum(blocked.length))}</strong>${escHtml(t(lang, "blockedAlertSuffix"))}</span></span>
      <button type="button" class="btn-quiet" data-scroll-blocked="1">${escHtml(t(lang, "btnJumpBlocked"))}</button>
    </div>`);
  }
  if (rev.grill_suggested) {
    const cN = rev.commits_since_review || 0, mN = (rev.modules_since_review || []).length;
    const lagSummary = lang === "zh" ? `+${fmtNum(cN)} 次提交（涉及 ${fmtNum(mN)} 个模块）` : `+${fmtNum(cN)} commits across ${fmtNum(mN)} module(s)`;
    alerts.push(`<div class="alert-strip alert-strip-warn">
      <span class="status-label"><span class="status-dot dot-warn"></span><span>${escHtml(t(lang, "reviewAlertPrefix"))}<strong>${escHtml(lagSummary)}</strong>${escHtml(t(lang, "reviewAlertSuffix"))}</span></span>
      <button type="button" class="btn-quiet" data-open-diff="1">${escHtml(t(lang, "btnViewDiff"))}</button>
    </div>`);
  }
  const alertHtml = alerts.length ? `<div class="alert-strip-stack">${alerts.join("")}</div>` : "";

  const blockedSection = blocked.length
    ? `<div class="platter-section" id="overview-blocked-section">
        <div class="section-head"><h2 class="section-title">${escHtml(t(lang, "actionNeededHead"))} (${blocked.length})</h2></div>
        ${_renderInboxTable(blocked, "blocked", graph, uiState, canMutate)}
      </div><div class="platter-divider"></div>`
    : "";

  const readyOpen = Boolean(uiState.readyDisclosureOpen || ready.some((r) => uiState.expandedKey === `ov-act::${r.task_id}`));
  const readySection = ready.length
    ? `<div class="platter-section">
        <details class="ready-disclosure" id="ready-disclosure"${readyOpen ? " open" : ""}>
          <summary>
            <span class="status-label"><span class="status-dot dot-warn"></span><span>${escHtml(t(lang, "readyDisclosureHead"))} (${ready.length})</span></span>
            <span class="small-note">${escHtml(t(lang, "readyDisclosureHint"))}</span>
          </summary>
          ${_renderInboxTable(ready, "ready", graph, uiState, canMutate)}
        </details>
      </div><div class="platter-divider"></div>`
    : (!blocked.length ? `<div class="platter-section"><span class="status-label"><span class="status-dot dot-ok"></span><span class="muted">${escHtml(t(lang, "actionCalmNote"))}</span></span></div><div class="platter-divider"></div>` : "");

  const mermaids = graph.system_mermaids || [];
  const dIdx = Math.min(uiState.overviewDiagramIdx || 0, Math.max(0, mermaids.length - 1));
  const diagramSwitcher = mermaids.length > 1
    ? `<div class="diagram-head"><div class="filter-group">${mermaids.map((m, idx) =>
        `<button type="button" class="filter-btn${idx === dIdx ? " is-active" : ""}" aria-pressed="${idx === dIdx}" data-diagram-idx="${idx}">${escHtml(String(m.title || `#${idx + 1}`).replace(/`/g, "").replace(/^\d+\.\s+/, ""))}</button>`
      ).join("")}</div></div>`
    : "";
  const activeDiagram = mermaids[dIdx] ? `${diagramSwitcher}<div class="diagram-box">${renderMermaidSvg(mermaids[dIdx].code, lang)}</div>` : "";

  const starterPaths = lang === "en"
    ? ["README.md", "ARCHITECTURE.md", "AGENTS.md", "README_CN.md", "docs/design/DESIGN.md"]
    : ["README_CN.md", "README.md", "ARCHITECTURE.md", "AGENTS.md", "docs/design/DESIGN.md"];
  const starterDocs = [];
  for (const sp of starterPaths) {
    const found = (graph.repo_docs || []).find((d) => d.path === sp);
    if (found && starterDocs.length < 4) starterDocs.push(found);
  }
  for (const d of graph.repo_docs || []) {
    if (!starterDocs.includes(d) && starterDocs.length < 3) starterDocs.push(d);
  }
  const starterHtml = starterDocs.map((d) =>
    `<button type="button" class="starter-link" data-jump-doc="${escHtml(d.path)}">
      <strong>${fmtInline(d.title)}</strong>
      <div class="row-sub mono">${escHtml(truncMiddle(d.path, 14, 16))} · ${escHtml(trCategory(lang, d.category))}</div>
    </button>`
  ).join("");

  const archItems = extractArchitectureHighlights(p.architecture_markdown || "");
  const archSummaryHtml = archItems.length
    ? `<div class="arch-summary">
        <div class="section-sub"><strong>${escHtml(t(lang, "archSummaryTitle"))}</strong></div>
        <ul class="arch-list">${archItems.map((it) => `<li><strong>${escHtml(it.heading)}</strong>${it.summary ? ` — ${escHtml(it.summary)}` : ""}</li>`).join("")}</ul>
        ${(graph.repo_docs || []).some((d) => d.path === "ARCHITECTURE.md") ? `<div class="link-row"><button type="button" class="btn-quiet" data-jump-doc="ARCHITECTURE.md">${escHtml(t(lang, "readArchBtn"))}</button></div>` : ""}
      </div>`
    : "";

  const dirs = graph.directory_map || [];
  const docsByPath = new Map((graph.repo_docs || []).map((d) => [d.path, d]));
  const dirRows = dirs.map((de) => {
    const key = `ov-dir::${de.path}`;
    const isExp = uiState.expandedKey === key;
    const label = lang === "zh" ? (de.label_zh || de.path) : (de.label_en || de.path);
    const summary = lang === "zh" ? (de.summary_zh || de.summary_en || "") : (de.summary_en || de.summary_zh || "");
    const expRow = isExp
      ? `<tr class="inline-expand-row"><td colspan="5"><div class="inline-expand-card">
          <div><strong>${escHtml(de.path)}</strong> · ${escHtml(label)}</div>
          <div class="muted">${escHtml(summary)}</div>
          <div class="link-row">${(de.doc_paths || []).map((dp) => {
            const doc = docsByPath.get(dp);
            return `<button type="button" class="btn-quiet" data-jump-doc="${escHtml(dp)}">${escHtml(doc ? doc.title : truncMiddle(dp, 12, 14))}</button>`;
          }).join("") || `<span class="small-note">${escHtml(t(lang, "noneText"))}</span>`}</div>
        </div></td></tr>`
      : "";
    return `<tr class="data-row" tabindex="0" aria-expanded="${isExp}" data-expand-key="${escHtml(key)}" data-expanded="${isExp}">
      <td class="mono"><span class="row-sig" aria-hidden="true">${isExp ? "▾" : "▸"}</span>${escHtml(de.path)}</td>
      <td><strong>${escHtml(label)}</strong><div class="row-sub">${fmtInline(summary)}</div></td>
      <td class="col-pri-3 num">${escHtml(de.domain || "-")}</td>
      <td class="col-pri-2 num">${escHtml(`${fmtNum(de.file_count)} / ${fmtNum(de.doc_count)}`)}</td>
      <td class="col-pri-2 num">${escHtml(fmtNum(de.total_lines))}</td>
    </tr>${expRow}`;
  }).join("");

  const topNote = p.identity === "template" ? t(lang, "templateGuideNote") : (p.is_day_zero ? t(lang, "dayZeroNote") : "");
  const docLoc = p.doc_loc != null ? ` · <span class="num">${escHtml(`${t(lang, "docLocLabel")} ${fmtNum(p.doc_loc)} ${t(lang, "linesUnit")}`)}</span>` : "";
  const canvasSummary = `<span>${escHtml(trStage(lang, p.stage))}</span> · <span class="num">${escHtml(`${fmtNum(p.domain_count)} ${t(lang, "domainsUnit")}`)}</span> · <span class="num">${escHtml(`${fmtNum(p.doc_count)} ${t(lang, "docsUnit")}`)}</span> · <span class="num">${escHtml(`${t(lang, "codeLocLabel")} ${fmtNum(p.total_loc)} ${t(lang, "linesUnit")}`)}</span>${docLoc}`;

  return {
    html: `<div class="orient-shell">
      <div class="canvas-bar">
        <span class="small-note">${canvasSummary}</span>
        ${topNote ? `<span class="small-note">${escHtml(topNote)}</span>` : ""}
      </div>
      <div class="platter">
        <div class="platter-section">
          <div class="overview-hero-head">
            <h1 class="overview-h1">${escHtml(p.name || t(lang, "brandFallback"))}</h1>
          </div>
          <p class="overview-lead">${escHtml(p.one_liner || t(lang, "overviewIntroTitle"))}</p>
          ${alertHtml}
          ${activeDiagram}
          ${archSummaryHtml}
        </div>
        <div class="platter-divider"></div>
        ${blockedSection}
        ${renderArchitectureDigestHtml(graph, lang)}
        <div class="platter-section">
          <div class="section-head"><h2 class="section-title">${escHtml(t(lang, "starterDocsTitle"))}</h2></div>
          <div class="starter-grid">${starterHtml}</div>
        </div>
        <div class="platter-divider"></div>
        ${readySection}
        <div class="platter-section">
          <div class="section-head"><h2 class="section-title">${escHtml(t(lang, "dirTableTitle"))}</h2></div>
          <table class="data-table">
            <thead><tr>
              <th>${escHtml(t(lang, "colDirPath"))}</th>
              <th>${escHtml(t(lang, "colDirRole"))}${_colHintHtml(lang, "colHiddenMid1", "colHiddenNarrow3")}</th>
              <th class="col-pri-3">${escHtml(t(lang, "colDirDomain"))}</th>
              <th class="col-pri-2">${escHtml(t(lang, "colDirFiles"))}</th>
              <th class="col-pri-2">${escHtml(t(lang, "colDirLoc"))}</th>
            </tr></thead>
            <tbody>${dirRows}</tbody>
          </table>
        </div>
      </div>
    </div>`,
    statusLeft: "",
    statusRight: "",
  };
}

export function renderBoundariesView(graph, uiState) {
  const lang = uiState.lang;
  const canMutate = !uiState.staticMode && !uiState.isRefreshing;
  const domains = graph.domains || [];
  const findings = graph.findings || [];
  const subMode = uiState.boundarySubMode || "matrix";

  const allModules = [];
  for (const d of domains) {
    for (const m of d.modules || []) {
      const hasIssue = (m.violation_count || 0) > 0 || (m.oversized_count || 0) > 0 || (m.git_lag || 0) > 0;
      allModules.push({ dom: d, mod: m, hasIssue });
    }
  }
  const issueTotal = allModules.filter((x) => x.hasIssue).length;
  const filteredMods = allModules.filter((x) => (!uiState.boundaryDomain || x.dom.id === uiState.boundaryDomain) && (!uiState.boundaryOnlyIssues || x.hasIssue));

  const filterHtml = `<div class="canvas-bar">
    <div class="canvas-row">
      <div class="filter-group">
        <button type="button" class="filter-btn${subMode === "matrix" ? " is-active" : ""}" aria-pressed="${subMode === "matrix"}" data-bmode="matrix">${escHtml(t(lang, "subModeBoundariesMatrix"))} (${allModules.length})</button>
        <button type="button" class="filter-btn${subMode === "map" ? " is-active" : ""}" aria-pressed="${subMode === "map"}" data-bmode="map">${escHtml(t(lang, "subModeBoundariesMap"))}</button>
        <button type="button" class="filter-btn${subMode === "findings" ? " is-active" : ""}" aria-pressed="${subMode === "findings"}" data-bmode="findings">${escHtml(t(lang, "subModeBoundariesFindings"))} (${findings.length})</button>
      </div>
      <label class="sr-only" for="boundary-domain-select">${escHtml(t(lang, "ariaDomainFilter"))}</label>
      <select class="input-ctl compact-select domain-select" id="boundary-domain-select" aria-label="${escHtml(t(lang, "ariaDomainFilter"))}">
        <option value="">${escHtml(t(lang, "filterAllDomains"))}</option>
        ${domains.map((d) => `<option value="${escHtml(d.id)}"${d.id === uiState.boundaryDomain ? " selected" : ""}>${escHtml(d.name)}</option>`).join("")}
      </select>
      ${subMode !== "findings" ? `<button type="button" class="filter-btn${uiState.boundaryOnlyIssues ? " is-active" : ""}" aria-pressed="${Boolean(uiState.boundaryOnlyIssues)}" data-action="toggle-only-issues">${escHtml(t(lang, "filterOnlyIssues"))} (${issueTotal})</button>` : ""}
    </div>
  </div>`;

  let bodyHtml = "", statusLeft = "", inspectorHtml = "";
  const useSplit = subMode !== "map";
  if (subMode === "matrix") {
    statusLeft = fmtStatusCount(lang, filteredMods.length, allModules.length, "modulesUnit");
    const hasModExp = filteredMods.some(({ mod }) => uiState.expandedKey === `bnd-mod::${mod.id}`);
    const rows = filteredMods.map(({ dom, mod, hasIssue }, idx) => {
      const key = `bnd-mod::${mod.id}`;
      const isExp = uiState.expandedKey === key;
      const dotCls = (mod.violation_count || 0) > 0 ? "dot-err" : (hasIssue ? "dot-warn" : "dot-ok");
      const pack = uiState.contextCache[mod.id] || graph.context_packs?.[mod.id];
      const maxLoc = mod.max_file_loc || 0, capLoc = mod.max_loc || 500;
      const barTone = maxLoc > capLoc ? "err" : (maxLoc >= capLoc * 0.85 ? "warn" : "");
      const maxPath = mod.max_file_path ? `${truncMiddle(mod.max_file_path, 12, 12)} (${maxLoc}/${capLoc})` : "-";
      const isDocOnly = (mod.loc || 0) === 0 && (mod.doc_loc || 0) > 0;
      const locCellHtml = isDocOnly
        ? `<div class="prop-cell"><span class="num">${escHtml(`${t(lang, "docLocLabel")} ${fmtNum(mod.doc_loc)} ${t(lang, "linesUnit")}`)}</span><div class="row-sub num">${escHtml(`${fmtNum(mod.doc_count || 0)} ${t(lang, "docsUnit")}`)}</div></div>`
        : `<div class="prop-cell"><span class="prop-inline">${renderPropBar(maxLoc, capLoc, barTone)}<span class="num">${escHtml(fmtNum(mod.loc))} ${escHtml(t(lang, "linesUnit"))}</span></span><div class="row-sub mono-trunc">${escHtml(maxPath)}</div></div>`;
      const briefText = mod.promise || mod.summary || "";
      if (isExp) inspectorHtml = buildContextPackHtml(pack, graph, lang, canMutate, uiState, "insp");
      const expRow = isExp ? `<tr class="inline-expand-row"><td colspan="5">${buildContextPackHtml(pack, graph, lang, canMutate, uiState, "inline")}</td></tr>` : "";
      return `<tr class="data-row" tabindex="${isExp || (!hasModExp && idx === 0) ? "0" : "-1"}" aria-expanded="${isExp}" data-expand-key="${escHtml(key)}" data-context-q="${escHtml(mod.id)}" data-expanded="${isExp}">
        <td>${_splitSig(isExp)}<strong>${fmtInline(mod.title || mod.id)}</strong><div class="row-sub mono">${escHtml(mod.id)}</div><div class="row-sub row-clamp-2" title="${escHtml(stripTicks(briefText))}">${fmtInline(briefText)}</div></td>
        <td><span class="status-label"><span class="status-dot ${dotCls}"></span>${escHtml(trStage(lang, mod.stage))}</span></td>
        <td class="col-pri-3">${escHtml(dom.name)}</td>
        <td class="col-pri-2">${locCellHtml}</td>
        <td class="col-pri-2"><div class="num">${escHtml(`${mod.violation_count || 0} ${t(lang, "violationsUnit")}`)}</div><div class="row-sub num">${escHtml(`${mod.git_lag || 0} ${t(lang, "docLagUnit")}`)}</div></td>
      </tr>${expRow}`;
    }).join("");
    bodyHtml = filteredMods.length
      ? `<table class="data-table"><thead><tr><th>${escHtml(t(lang, "colModName"))}${_colHintHtml(lang, "colHiddenMid1", "colHiddenNarrow3")}</th><th class="num">${escHtml(t(lang, "colModStage"))}</th><th class="col-pri-3">${escHtml(t(lang, "colModDomain"))}</th><th class="col-pri-2">${escHtml(t(lang, "colModLoc"))}</th><th class="col-pri-2">${escHtml(t(lang, "colModDeps"))}</th></tr></thead><tbody>${rows}</tbody></table>`
      : `<div class="empty-state"><div>${escHtml(t(lang, "emptyFiltered"))}</div><button type="button" class="btn-quiet" data-clear-filters="boundaries">${escHtml(t(lang, "clearFilters"))}</button></div>`;
  } else if (subMode === "map") {
    const focusDom = domains.find((d) => d.id === uiState.boundaryDomain);
    const hasDomIssue = (d) => (d.violations || []).length > 0 || (d.oversized_count || 0) > 0 || (d.max_git_lag || 0) > 0;
    const hasModIssue = (m) => (m.violation_count || 0) > 0 || (m.oversized_count || 0) > 0 || (m.git_lag || 0) > 0;
    let mapBody = "";
    if (focusDom) {
      const shownMods = uiState.boundaryOnlyIssues ? (focusDom.modules || []).filter(hasModIssue) : (focusDom.modules || []);
      statusLeft = fmtStatusCount(lang, shownMods.length, (focusDom.modules || []).length, "modulesUnit");
      mapBody = shownMods.length ? `<div class="diagram-box">${renderModuleMapSvg({ ...focusDom, modules: shownMods }, lang)}</div>` : `<div class="empty-state"><div>${escHtml(t(lang, "emptyFiltered"))}</div><button type="button" class="btn-quiet" data-clear-filters="boundaries">${escHtml(t(lang, "clearFilters"))}</button></div>`;
    } else {
      const shownDoms = uiState.boundaryOnlyIssues ? domains.filter(hasDomIssue) : domains;
      statusLeft = fmtStatusCount(lang, shownDoms.length, domains.length, "domainsUnit");
      mapBody = shownDoms.length ? `<div class="diagram-box">${renderDomainMapSvg(shownDoms, graph.domain_edges || [], lang)}</div>` : `<div class="empty-state"><div>${escHtml(t(lang, "emptyFiltered"))}</div><button type="button" class="btn-quiet" data-clear-filters="boundaries">${escHtml(t(lang, "clearFilters"))}</button></div>`;
    }
    const backBtn = focusDom ? `<button type="button" class="btn-quiet" data-zoom-domain="">${escHtml(t(lang, "backAllDomains"))}</button>` : "";
    bodyHtml = `<div class="platter-section"><div class="section-head"><h2 class="section-title">${escHtml(focusDom ? focusDom.name : t(lang, "subModeBoundariesMap"))}</h2>${backBtn}</div>${mapBody}</div>`;
  } else {
    const filteredFindings = findings.filter((f) => !uiState.boundaryDomain || f.domain === uiState.boundaryDomain || (!f.domain && String(f.path || "").includes(uiState.boundaryDomain)));
    statusLeft = fmtStatusCount(lang, filteredFindings.length, findings.length, "findingsUnit");
    const hasFndExp = filteredFindings.some((_, idx) => uiState.expandedKey === `bnd-fnd::${idx}`);
    const rows = filteredFindings.map((f, idx) => {
      const key = `bnd-fnd::${idx}`;
      const isExp = uiState.expandedKey === key;
      const dotCls = f.severity === "error" ? "dot-err" : "dot-warn";
      const rawPack = uiState.contextCache[f.path] || (f.module ? graph.context_packs?.[f.module] : null);
      const hasModPack = Boolean(rawPack?.module?.id || rawPack?.task?.id);
      const locStr = f.line ? `${f.path}:${f.line}` : String(f.path || "");
      const shortLoc = `${truncMiddle(f.path, 14, 16)}${f.line ? `:${f.line}` : ""}`;
      const docNote = !hasModPack && rawPack?.document?.summary ? `<div class="row-sub muted">${escHtml(rawPack.document.summary)}</div>` : "";
      const buildFndCard = (pfx) => hasModPack ? buildContextPackHtml({ ...rawPack, finding_msg: f.message, finding_loc: locStr }, graph, lang, canMutate, uiState, pfx) : `<div class="inline-expand-card"><div class="copy-row"><span class="mono">${escHtml(locStr)}</span><button type="button" class="btn-quiet" data-copy-text="${escHtml(locStr)}">${escHtml(t(lang, "copyBtn"))}</button></div><div>${escHtml(f.message)}</div>${docNote}</div>`;
      if (isExp) inspectorHtml = buildFndCard("insp");
      const expRow = isExp ? `<tr class="inline-expand-row"><td colspan="3">${buildFndCard("inline")}</td></tr>` : "";
      return `<tr class="data-row" tabindex="${isExp || (!hasFndExp && idx === 0) ? "0" : "-1"}" aria-expanded="${isExp}" data-expand-key="${escHtml(key)}" data-context-q="${escHtml(f.path)}" data-expanded="${isExp}">
        <td>${_splitSig(isExp)}<strong>${escHtml(trRuleId(lang, f.rule_id))}</strong><div class="row-sub">${escHtml(f.message)}</div></td>
        <td><span class="status-label"><span class="status-dot ${dotCls}"></span>${escHtml(trSeverity(lang, f.severity))}</span></td>
        <td class="col-pri-2 mono-trunc">${escHtml(shortLoc)}</td>
      </tr>${expRow}`;
    }).join("");
    bodyHtml = filteredFindings.length
      ? `<table class="data-table"><thead><tr><th>${escHtml(t(lang, "findingColRule"))}${_colHintHtml(lang, "", "colHiddenMid1")}</th><th>${escHtml(t(lang, "findingColSev"))}</th><th class="col-pri-2">${escHtml(t(lang, "findingColLoc"))}</th></tr></thead><tbody>${rows}</tbody></table>`
      : `<div class="empty-state"><div>${escHtml(findings.length === 0 ? t(lang, "findingsClean") : t(lang, "emptyFiltered"))}</div>${findings.length ? `<button type="button" class="btn-quiet" data-clear-filters="boundaries">${escHtml(t(lang, "clearFilters"))}</button>` : ""}</div>`;
  }

  const paneHtml = useSplit ? `<aside class="inspector-pane" aria-label="${escHtml(t(lang, "ariaInspector"))}">${inspectorHtml || `<div class="inspector-empty">${escHtml(t(lang, "inspectorEmptyNote"))}</div>`}</aside>` : "";
  return {
    html: `<div class="mgmt-shell">${filterHtml}<div class="platter mgmt-platter"><div class="mgmt-split${useSplit ? " has-inspector" : ""}"><div class="platter-scroll" id="boundaries-scroll">${bodyHtml}</div>${paneHtml}</div></div></div>`,
    statusLeft,
    statusRight: `${t(lang, "provFact")} · ${fmtNum(graph.project?.total_loc || 0)} ${t(lang, "linesUnit")}`,
  };
}

export function renderRoadmapView(graph, uiState) {
  const lang = uiState.lang;
  const canMutate = !uiState.staticMode && !uiState.isRefreshing;
  const subMode = uiState.roadmapSubMode || "tasks";
  const domains = graph.domains || [], provNodes = graph.provenance_nodes || [];

  const counts = { all: 0, blocked: 0, ready_for_check: 0, active: 0, todo: 0, done: 0 };
  const bucketOf = (st) => (st === "blocked" ? "blocked" : (st === "ready_for_check" ? "ready_for_check" : ((st === "active" || st === "doing" || st === "in_progress") ? "active" : (st === "done" ? "done" : "todo"))));
  const allRows = [];
  for (const dom of domains) {
    const msGroups = [...(dom.now_milestones || []), ...(dom.next_milestones || []), ...(dom.later_milestones || []), ...((dom.done_milestones || []).filter((m) => uiState.roadmapArchived || !m.archived))];
    for (const ms of msGroups) {
      for (const tk of ms.tasks || []) { counts.all += 1; counts[bucketOf(tk.state)] += 1; allRows.push({ dom, ms, tk }); }
    }
  }

  const filterHtml = `<div class="canvas-bar">
    <div class="canvas-row">
      <div class="filter-group">
        <button type="button" class="filter-btn${subMode === "tasks" ? " is-active" : ""}" aria-pressed="${subMode === "tasks"}" data-rmode="tasks">${escHtml(t(lang, "subModeRoadmapTasks"))}</button>
        <button type="button" class="filter-btn${subMode === "trace" ? " is-active" : ""}" aria-pressed="${subMode === "trace"}" data-rmode="trace">${escHtml(t(lang, "subModeRoadmapTrace"))} (${provNodes.length})</button>
        <button type="button" class="filter-btn${subMode === "diff" ? " is-active" : ""}" aria-pressed="${subMode === "diff"}" data-rmode="diff">${escHtml(t(lang, "subModeRoadmapDiff"))}</button>
      </div>
      ${subMode === "tasks" ? `<div class="filter-group">
        <button type="button" class="filter-btn${!uiState.roadmapState ? " is-active" : ""}" aria-pressed="${!uiState.roadmapState}" data-rstate="">${escHtml(t(lang, "filterAllStates"))} ${counts.all}</button>
        <button type="button" class="filter-btn${uiState.roadmapState === "blocked" ? " is-active" : ""}" aria-pressed="${uiState.roadmapState === "blocked"}" data-rstate="blocked">${escHtml(trTaskState(lang, "blocked"))} ${counts.blocked}</button>
        <button type="button" class="filter-btn${uiState.roadmapState === "ready_for_check" ? " is-active" : ""}" aria-pressed="${uiState.roadmapState === "ready_for_check"}" data-rstate="ready_for_check">${escHtml(trTaskState(lang, "ready_for_check"))} ${counts.ready_for_check}</button>
        <button type="button" class="filter-btn${uiState.roadmapState === "active" ? " is-active" : ""}" aria-pressed="${uiState.roadmapState === "active"}" data-rstate="active">${escHtml(trTaskState(lang, "active"))} ${counts.active}</button>
        <button type="button" class="filter-btn${uiState.roadmapState === "todo" ? " is-active" : ""}" aria-pressed="${uiState.roadmapState === "todo"}" data-rstate="todo">${escHtml(t(lang, "filterTodoStates"))} ${counts.todo}</button>
        <button type="button" class="filter-btn${uiState.roadmapState === "done" ? " is-active" : ""}" aria-pressed="${uiState.roadmapState === "done"}" data-rstate="done">${escHtml(trTaskState(lang, "done"))} ${counts.done}</button>
      </div>` : ""}
    </div>
    ${subMode === "tasks" ? `<div class="canvas-row">
      <button type="button" class="filter-btn${uiState.roadmapSwimlane ? " is-active" : ""}" aria-pressed="${Boolean(uiState.roadmapSwimlane)}" data-action="toggle-swimlane">${escHtml(t(lang, "showSwimlane"))}</button>
      <label class="check-label"><input type="checkbox" id="chk-archived"${uiState.roadmapArchived ? " checked" : ""} /> ${escHtml(t(lang, "showCompletedArchived"))}</label>
    </div>` : ""}
  </div>`;

  let bodyHtml = "", statusLeft = "", inspectorHtml = "";
  if (subMode === "tasks") {
    const visible = allRows.filter((r) => !uiState.roadmapState || bucketOf(r.tk.state) === uiState.roadmapState);
    statusLeft = fmtStatusCount(lang, visible.length, allRows.length, "tasksUnit");
    let firstParent = "", lastDomId = "", lastMsId = "", renderedTkIdx = 0;
    const hasTkExp = visible.some(({ dom, ms, tk }) => !uiState.collapsedGroups?.has(`dom:${dom.id}`) && !uiState.collapsedGroups?.has(`ms:${ms.id}`) && uiState.expandedKey === `rm-tk::${tk.id}`);
    const trs = [];
    for (const { dom, ms, tk } of visible) {
      const domCol = uiState.collapsedGroups?.has(`dom:${dom.id}`);
      if (dom.id !== lastDomId) {
        lastDomId = dom.id; lastMsId = "";
        if (!firstParent) firstParent = dom.name;
        trs.push(`<tr class="data-row" data-parent-path="${escHtml(dom.name)}" data-toggle-group="dom:${escHtml(dom.id)}"><td colspan="4"><button type="button" class="tree-group-toggle" aria-expanded="${!domCol}">${domCol ? "▸" : "▾"} <strong>${escHtml(dom.name)}</strong></button> <span class="small-note">${escHtml(trStage(lang, dom.stage))}</span></td></tr>`);
      }
      if (domCol) continue;
      const msCol = uiState.collapsedGroups?.has(`ms:${ms.id}`);
      const pPath = `${dom.name} > ${ms.name}`;
      if (ms.id !== lastMsId) {
        lastMsId = ms.id;
        if (!firstParent || firstParent === dom.name) firstParent = pPath;
        trs.push(`<tr class="data-row" data-parent-path="${escHtml(pPath)}" data-toggle-group="ms:${escHtml(ms.id)}"><td colspan="4" class="tree-cell-d1">${_treeGuides(1)}<button type="button" class="tree-group-toggle" aria-expanded="${!msCol}">${msCol ? "▸" : "▾"} <strong>${escHtml(ms.id)}</strong> · ${escHtml(ms.name)}</button> <span class="prop-inline">${renderPropBar(ms.done_tasks, ms.total_tasks, "ok")}<span class="small-note num">${ms.done_tasks}/${ms.total_tasks}</span></span></td></tr>`);
      }
      if (msCol) continue;
      if (firstParent === dom.name) firstParent = pPath;
      const key = `rm-tk::${tk.id}`, isExp = uiState.expandedKey === key;
      const rowTab = isExp || (!hasTkExp && renderedTkIdx === 0) ? "0" : "-1";
      renderedTkIdx += 1;
      const dotCls = tk.state === "blocked" ? "dot-err" : (tk.state === "ready_for_check" ? "dot-warn" : (tk.state === "done" ? "dot-ok" : "dot-idle"));
      const pack = uiState.contextCache[tk.id] || taskPackFromGraph(graph, dom, ms, tk);
      const tkDepth = Math.min(4, Math.max(2, Number(tk.depth) || 2));
      const cellCls = `tree-cell-d${tkDepth}`;
      const srcDec = [...(tk.sources || []), ...(tk.decisions || [])].join(", ") || (tk.specs || []).join(", ") || "-";
      if (isExp) inspectorHtml = buildContextPackHtml(pack, graph, lang, canMutate, uiState, "insp");
      trs.push(`<tr class="data-row" tabindex="${rowTab}" aria-expanded="${isExp}" data-parent-path="${escHtml(pPath)}" data-expand-key="${escHtml(key)}" data-context-q="${escHtml(tk.id)}" data-expanded="${isExp}">
        <td class="${cellCls}">${_treeGuides(tkDepth)}${_splitSig(isExp)}<strong>${escHtml(tk.id)}</strong> · ${fmtInline(tk.title)}</td>
        <td class="num"><span class="status-label"><span class="status-dot ${dotCls}"></span>${escHtml(trTaskState(lang, tk.state))}</span></td>
        <td class="col-pri-2 num">${escHtml(trHumanCheck(lang, tk.human_check))}</td>
        <td class="col-pri-3"><div class="mono row-clamp-2" title="${escHtml(srcDec)}">${escHtml(srcDec)}</div></td>
      </tr>`);
      if (isExp) trs.push(`<tr class="inline-expand-row"><td colspan="4">${buildContextPackHtml(pack, graph, lang, canMutate, uiState, "inline")}</td></tr>`);
    }
    const swimHtml = uiState.roadmapSwimlane ? `<div class="platter-section"><div class="diagram-box">${renderTimelineSvg(graph, lang)}</div></div>` : "";
    bodyHtml = visible.length
      ? `${swimHtml}<div class="sticky-parent-bar" id="roadmap-sticky-parent">${escHtml(t(lang, "parentPathPrefix"))}${escHtml(firstParent)}</div>
        <table class="data-table tree-table"><thead><tr><th>${escHtml(t(lang, "colTaskItem"))}${_colHintHtml(lang, "colHiddenMid1", "colHiddenNarrow2")}</th><th class="num">${escHtml(t(lang, "colTaskState"))}</th><th class="col-pri-2 num">${escHtml(t(lang, "colTaskSignoff"))}</th><th class="col-pri-3">${escHtml(t(lang, "colTaskSources"))}</th></tr></thead><tbody>${trs.join("")}</tbody></table>`
      : `<div class="empty-state"><div>${escHtml(t(lang, "emptyFiltered"))}</div><button type="button" class="btn-quiet" data-clear-filters="roadmap">${escHtml(t(lang, "clearFilters"))}</button></div>`;
  } else if (subMode === "trace") {
    ({ statusLeft, bodyHtml, inspectorHtml } = renderRoadmapTraceHtml(provNodes, uiState, _colHintHtml));
  } else {
    ({ statusLeft, bodyHtml, inspectorHtml } = renderRoadmapDiffHtml(graph, uiState, _colHintHtml));
  }

  const useSplit = subMode !== "trace";
  const rmPane = useSplit ? `<aside class="inspector-pane" aria-label="${escHtml(t(lang, "ariaInspector"))}">${inspectorHtml || `<div class="inspector-empty">${escHtml(t(lang, "inspectorEmptyNote"))}</div>`}</aside>` : "";
  return {
    html: `<div class="mgmt-shell">${filterHtml}<div class="platter mgmt-platter"><div class="mgmt-split${useSplit ? " has-inspector" : ""}"><div class="platter-scroll" id="roadmap-scroll">${bodyHtml}</div>${rmPane}</div></div></div>`,
    statusLeft,
    statusRight: `${t(lang, "provFact")} · HEAD ${truncMiddle(graph.project?.head_sha || "-", 7, 5)}`,
  };
}

export function renderDocsView(graph, uiState) {
  const lang = uiState.lang, docs = graph.repo_docs || [];
  const doc = docs.find((d) => d.path === uiState.selectedDocPath) || docs[0];
  const { proseHtml, sidenotes } = renderDocContentAndSidenotes(doc, graph, lang);
  const sidenoteHtml = sidenotes.map((n) =>
    `<div class="sidenote-item" tabindex="0" data-note-id="${escHtml(n.id)}"${n.anchorSec ? ` data-anchor-sec="${escHtml(n.anchorSec)}"` : ""}>
      <div><strong>${escHtml(stripTicks(n.title))}</strong> <span class="muted">[${escHtml(n.tag)}]</span></div>
      <div>${fmtInline(n.body)}</div>
      ${n.traceId ? `<button type="button" class="btn-quiet" data-jump-trace="${escHtml(n.traceId)}">${escHtml(n.traceId)}</button>` : ""}
      ${n.copyPath ? `<button type="button" class="btn-quiet" data-copy-text="${escHtml(n.copyPath)}">${escHtml(t(lang, "copyBtn"))}</button>` : ""}
    </div>`
  ).join("");

  return {
    html: `<div class="reading-shell">
      <div class="reading-sticky-path">
        <span>${escHtml(doc ? `${trCategory(lang, doc.category)} / ${doc.title}` : "-")}</span>
        <span class="mono-trunc num">${escHtml(doc ? `${doc.path} · ${fmtNum(doc.line_count)} ${t(lang, "linesUnit")}` : "")}</span>
      </div>
      <div class="reading-grid">
        <div class="platter reading-platter">${proseHtml || `<div class="empty-state">${escHtml(t(lang, "emptyFiltered"))}</div>`}</div>
        <aside class="sidenote-rail" aria-label="${escHtml(t(lang, "sidenoteTitle"))}">${sidenoteHtml}</aside>
      </div>
    </div>`,
    sidenotes,
    statusLeft: "",
    statusRight: "",
  };
}
