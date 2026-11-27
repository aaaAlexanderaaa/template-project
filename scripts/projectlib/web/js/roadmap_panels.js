// Role: Pure HTML renderers for Roadmap Provenance Lineage & Git Diff + Test Verification sub-tabs with inspector support.
// Out of scope: Overview/Boundaries/Docs views (views.js), network calls (app.js), and raw SVG math (charts.js).
// Anchors: spec=ui.perspective-web, docs/design/DESIGN.md, SRC-016, SRC-017, SRC-022, SRC-040

import { escHtml, fmtInline, stripTicks, truncMiddle, fmtNum, fmtStatusCount, renderPropBar, t, trDecisionStatus, trDiffDomain, trFileStatus } from "./i18n.js";
import { renderProvenanceSvg } from "./charts.js";

export function renderRoadmapTraceHtml(provNodes, uiState, colHintFn) {
  const lang = uiState.lang;
  let inspectorHtml = "";
  const hasExp = provNodes.some((pn) => uiState.expandedKey === `rm-tr::${pn.id}`);
  const rows = provNodes.map((pn, idx) => {
    const tr = pn.trace || {};
    const key = `rm-tr::${pn.id}`;
    const isExp = uiState.expandedKey === key;
    const isSrc = (tr.anchor_type || pn.kind) === "source";
    const dotCls = isSrc ? "dot-ok" : (tr.status === "superseded" ? "dot-idle" : (tr.status === "proposed" ? "dot-warn" : "dot-accent"));
    const statusTxt = isSrc ? t(lang, "provHuman") : trDecisionStatus(lang, tr.status || "current");
    const modButtons = (tr.modules || []).map((m) => {
      const mid = m.id || m;
      return `<button type="button" class="btn-quiet" data-open-module="${escHtml(mid)}">${escHtml(mid)}</button>`;
    }).join("");
    const designButtons = (tr.design_docs || []).map((dp) => `<button type="button" class="btn-quiet" data-jump-doc="${escHtml(dp)}">${escHtml(truncMiddle(dp, 14, 16))}</button>`).join("");
    const detailCard = `<div class="inline-expand-card">
      <div><strong>${fmtInline(pn.label || pn.id)}</strong>${tr.date ? ` · <span class="small-note">${escHtml(tr.date)}</span>` : ""}</div>
      ${tr.quote ? `<div class="quote-box">${escHtml(tr.quote)}</div>` : ""}
      <div class="diagram-box">${renderProvenanceSvg(pn, lang)}</div>
      <div class="link-row">
        ${tr.doc_path ? `<button type="button" class="btn-quiet" data-jump-doc="${escHtml(tr.doc_path)}">${escHtml(t(lang, "readDocBtn"))}</button>` : ""}
        ${designButtons}${modButtons}
      </div>
    </div>`;
    if (isExp) inspectorHtml = detailCard;
    const expRow = isExp ? `<tr class="inline-expand-row"><td colspan="4">${detailCard}</td></tr>` : "";
    const rawLinks = isSrc
      ? [...(tr.decisions || []).map((d) => d.id || d), ...(tr.open_or_pending_tasks || []).map((x) => x.id || x)].join(", ")
      : [
          ...(tr.sources || []).map((s) => s.id || s),
          ...(tr.modules || []).map((m) => m.id || m),
          ...(tr.open_or_pending_tasks || []).map((x) => x.id || x),
        ].join(", ");
    const taskTotal = (tr.verified_done_count || 0) + (tr.open_or_pending_tasks?.length || 0);
    const impactTxt = `${fmtNum((tr.modules || []).length)} ${t(lang, "modulesUnit")} · ${fmtNum(taskTotal)} ${t(lang, "tasksUnit")}`;
    return `<tr class="data-row" tabindex="${isExp || (!hasExp && idx === 0) ? "0" : "-1"}" aria-expanded="${isExp}" data-expand-key="${escHtml(key)}" data-expanded="${isExp}">
      <td><span class="row-sig" aria-hidden="true">${isExp ? "▾" : "▸"}</span><strong>${escHtml(truncMiddle(stripTicks(pn.label), 38, 24))}</strong></td>
      <td class="num"><span class="status-label"><span class="status-dot ${dotCls}"></span>${escHtml(statusTxt)}</span></td>
      <td class="col-pri-2 num">${escHtml(impactTxt)}</td>
      <td class="col-pri-3 mono">${escHtml(truncMiddle(rawLinks || "-", 36, 22))}</td>
    </tr>${expRow}`;
  }).join("");

  return {
    statusLeft: fmtStatusCount(lang, provNodes.length, provNodes.length, "lineageUnit"),
    inspectorHtml,
    bodyHtml: `<table class="data-table">
      <thead><tr>
        <th>${escHtml(t(lang, "srcTraceHead"))}${colHintFn(lang, "colHiddenMid1", "colHiddenNarrow2")}</th>
        <th>${escHtml(t(lang, "colTaskState"))}</th>
        <th class="col-pri-2">${escHtml(t(lang, "colTraceScope"))}</th>
        <th class="col-pri-3">${escHtml(t(lang, "colTraceLinks"))}</th>
      </tr></thead>
      <tbody>${rows}</tbody>
    </table>`,
  };
}

export function renderRoadmapDiffHtml(graph, uiState, colHintFn) {
  const lang = uiState.lang;
  const refs = graph.project?.recent_refs || [];
  const commitSubj = Object.fromEntries((graph.project?.recent_commits || []).map((c) => [c.sha, c.subject || ""]));
  const diff = uiState.diff || graph.initial_diff || null;
  const files = [];
  for (const domGroup of diff?.domains || []) {
    const items = Array.isArray(domGroup.changed_files) ? domGroup.changed_files : (Array.isArray(domGroup.files) ? domGroup.files : []);
    for (const f of items) {
      const addN = Number(f?.added || 0), delN = Number(f?.deleted || 0);
      const hasDelta = f && typeof f === "object" && (f.added != null || f.deleted != null);
      const delta = hasDelta ? `+${addN} / -${delN}` : "";
      files.push({ domain: trDiffDomain(lang, domGroup.domain), path: typeof f === "string" ? f : (f.path || ""), status: f.status || "modified", delta, mag: addN + delN });
    }
  }
  const maxMag = Math.max(1, ...files.map((f) => f.mag || 0));

  const tr = graph.test_run;
  const testCard = tr && tr.command
    ? `<div class="platter-section">
        <div class="section-head">
          <h2 class="section-title">${escHtml(t(lang, "testRunTitle"))}</h2>
          <span class="status-label"><span class="status-dot ${Number(tr.exit_code) === 0 ? "dot-ok" : "dot-err"}"></span>${escHtml(`${t(lang, "testRunExit")}: ${tr.exit_code}`)}</span>
        </div>
        <div class="row-sub mono">${escHtml(tr.command)}${tr.head_sha ? ` · HEAD ${escHtml(truncMiddle(tr.head_sha, 7, 5))}` : ""}</div>
        ${tr.output_tail ? `<details class="diagram-src-toggle"><summary>${escHtml(t(lang, Number(tr.exit_code) === 0 ? "testPassed" : "testFailed"))}</summary><pre class="log-pre">${escHtml(tr.output_tail)}</pre></details>` : ""}
      </div><div class="platter-divider"></div>`
    : `<div class="platter-section"><div class="small-note">${escHtml(t(lang, "testRunEmpty"))}</div></div><div class="platter-divider"></div>`;

  const disAttr = uiState.staticMode ? ` disabled title="${escHtml(t(lang, "staticReadonlyTip"))}"` : "";
  const refSel = `<div class="platter-section">
    <div class="section-head">
      <label class="check-label" for="diff-base-select">${escHtml(t(lang, "diffBaseLabel"))}
        <select class="input-ctl compact-select" id="diff-base-select"${disAttr}>
          <option value="">${escHtml(t(lang, "diffNoBase"))}</option>
          ${refs.map((r) => {
            const refVal = typeof r === "string" ? r : (r?.sha || "");
            const subj = (typeof r === "object" && r?.subject) || commitSubj[refVal] || "";
            const label = subj ? `${truncMiddle(refVal, 7, 5)} · ${subj}` : truncMiddle(refVal, 10, 6);
            return `<option value="${escHtml(refVal)}"${refVal === uiState.diffBase ? " selected" : ""}>${escHtml(label)}</option>`;
          }).join("")}
        </select>
      </label>
      <span class="small-note num">${escHtml(`${t(lang, "drawerCommits")}: ${graph.review?.commits_since_review || 0}`)}</span>
    </div>
    ${uiState.staticMode && !graph.initial_diff ? `<div class="small-note">${escHtml(t(lang, "diffStaticNotice"))}</div>` : ""}
  </div><div class="platter-divider"></div>`;

  let inspectorHtml = "";
  const hasDiffExp = files.some((_, i) => uiState.expandedKey === `rm-df::${i}`);
  const rows = files.map((f, i) => {
    const key = `rm-df::${i}`;
    const isExp = uiState.expandedKey === key;
    const stTxt = f.delta ? `${trFileStatus(lang, f.status)} · ${f.delta}` : trFileStatus(lang, f.status);
    const detailCard = `<div class="inline-expand-card"><div class="copy-row"><span class="mono">${escHtml(f.path)}</span><button type="button" class="btn-quiet" data-copy-text="${escHtml(f.path)}">${escHtml(t(lang, "copyBtn"))}</button></div><div class="row-sub">${escHtml(f.domain)} · ${escHtml(stTxt)}</div></div>`;
    if (isExp) inspectorHtml = detailCard;
    const expRow = isExp ? `<tr class="inline-expand-row"><td colspan="3">${detailCard}</td></tr>` : "";
    const deltaCell = f.mag > 0 ? `<span class="prop-inline">${renderPropBar(f.mag, maxMag)}<span>${escHtml(stTxt)}</span></span>` : escHtml(stTxt);
    return `<tr class="data-row" tabindex="${isExp || (!hasDiffExp && i === 0) ? "0" : "-1"}" aria-expanded="${isExp}" data-expand-key="${escHtml(key)}" data-expanded="${isExp}">
      <td class="mono-trunc"><span class="row-sig sig-inline" aria-hidden="true">${isExp ? "▾" : "▸"}</span><span class="row-sig sig-split" aria-hidden="true">${isExp ? "›" : "▸"}</span>${escHtml(truncMiddle(f.path, 16, 18))}</td>
      <td class="num">${escHtml(f.domain)}</td>
      <td class="col-pri-2 num">${deltaCell}</td>
    </tr>${expRow}`;
  }).join("");

  const diffErrHtml = uiState.diffError
    ? `<div class="platter-section"><div class="alert-strip alert-strip-err"><span class="status-label"><span class="status-dot dot-err"></span><span>${escHtml(`${t(lang, "diffLoadError")}${uiState.diffError}`)}</span></span><button type="button" class="btn-quiet" data-action="retry-diff">${escHtml(t(lang, "retryBtn"))}</button></div></div>`
    : "";
  const emptyMsg = uiState.staticMode && !diff ? t(lang, "diffStaticNotice") : t(lang, "diffClean");
  const diffBody = files.length
    ? `<table class="data-table"><thead><tr><th>${escHtml(t(lang, "diffHeadFile"))}${colHintFn(lang, "", "colHiddenMid1")}</th><th>${escHtml(t(lang, "diffHeadDomain"))}</th><th class="col-pri-2">${escHtml(t(lang, "diffHeadDelta"))}</th></tr></thead><tbody>${rows}</tbody></table>`
    : (diffErrHtml ? "" : `<div class="empty-state"><div>${escHtml(emptyMsg)}</div></div>`);

  return {
    statusLeft: fmtStatusCount(lang, files.length, files.length, "changedFilesUnit"),
    inspectorHtml,
    bodyHtml: `${testCard}${refSel}${diffErrHtml}${diffBody}`,
  };
}
