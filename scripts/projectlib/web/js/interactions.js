// Role: Document-level keyboard, focus-containment, focus-preservation, clipboard fallback, and hover navigation handlers.
// Out of scope: uiState ownership, click routing, and rendering (app.js); HTML string assembly (views.js).
// Anchors: spec=ui.perspective-web, docs/design/DESIGN.md, ADR-007, ADR-010, SRC-040

const NATIVE_CONTROLS = "button,a,input,select,textarea,summary";
const FOCUSABLE_SEL = 'button:not(:disabled), [href], input:not(:disabled), select:not(:disabled), textarea:not(:disabled), summary, [tabindex]:not([tabindex="-1"])';
const PROSE_ANCHORS = ".md-prose [data-sec], .md-prose [data-sec-owner]";

function escCss(val) {
  return typeof window !== "undefined" && window.CSS?.escape ? window.CSS.escape(val) : String(val || "").replace(/"/g, '\\"');
}

export async function copyTextWithFeedback(copyEl, copiedLabel, defaultLabel) {
  const txt = copyEl?.dataset?.copyText || "";
  if (!txt) return false;
  let copied = false;
  try {
    if (typeof navigator !== "undefined" && navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(txt);
      copied = true;
    }
  } catch { /* fallback below */ }
  if (!copied && typeof document !== "undefined" && typeof document.createElement === "function") {
    try {
      const ta = document.createElement("textarea");
      ta.value = txt;
      ta.className = "sr-only";
      ta.setAttribute("readonly", "");
      document.body.appendChild(ta);
      ta.select?.();
      copied = Boolean(document.execCommand?.("copy"));
      ta.remove?.();
    } catch { /* clipboard unavailable */ }
  }
  if (copied && copyEl) {
    clearTimeout(copyEl._copyTimer);
    copyEl.textContent = copiedLabel;
    copyEl._copyTimer = setTimeout(() => { copyEl.textContent = defaultLabel; }, 1600);
  }
  return copied;
}

function closeMoreMenuWithFocus() {
  const moreMenu = document.getElementById("more-menu");
  if (!moreMenu || moreMenu.hidden) return false;
  moreMenu.hidden = true;
  const btnMore = document.getElementById("btn-more");
  btnMore?.setAttribute("aria-expanded", "false");
  btnMore?.focus?.();
  return true;
}

function setSidenoteLinked(sec, active) {
  if (!sec) return;
  document.querySelectorAll(".sidenote-item[data-anchor-sec]").forEach((el) => {
    if (el.dataset.anchorSec === sec) el.classList.toggle("is-linked", active);
  });
}

export function captureFocusToken(panelEl) {
  const active = typeof document !== "undefined" ? document.activeElement : null;
  if (!active || !panelEl || typeof panelEl.contains !== "function" || !panelEl.contains(active)) return null;
  const insp = active.closest?.(".inspector-pane");
  const inspItems = insp ? [...insp.querySelectorAll(FOCUSABLE_SEL)] : [];
  return {
    id: active.id || "",
    expandKey: active.dataset?.expandKey || "",
    bmode: active.dataset?.bmode || "",
    rmode: active.dataset?.rmode || "",
    rstate: active.dataset?.rstate ?? null,
    action: active.dataset?.action || "",
    diagramIdx: active.dataset?.diagramIdx ?? null,
    toggleGroup: active.closest?.("tr[data-toggle-group]")?.dataset?.toggleGroup || "",
    inspIndex: insp ? inspItems.indexOf(active) : -1,
    selStart: typeof active.selectionStart === "number" ? active.selectionStart : null,
    selEnd: typeof active.selectionEnd === "number" ? active.selectionEnd : null,
  };
}

export function restoreFocusToken(panelEl, tok) {
  if (!tok || !panelEl || typeof panelEl.querySelector !== "function") return;
  let next = null;
  if (tok.id) next = document.getElementById(tok.id);
  else if (tok.expandKey) next = panelEl.querySelector(`tr[data-expand-key="${escCss(tok.expandKey)}"]`);
  else if (tok.bmode) next = panelEl.querySelector(`[data-bmode="${escCss(tok.bmode)}"]`);
  else if (tok.rmode) next = panelEl.querySelector(`[data-rmode="${escCss(tok.rmode)}"]`);
  else if (tok.rstate !== null) next = panelEl.querySelector(`[data-rstate="${escCss(tok.rstate)}"]`);
  else if (tok.action) next = panelEl.querySelector(`[data-action="${escCss(tok.action)}"]`);
  else if (tok.diagramIdx !== null) next = panelEl.querySelector(`[data-diagram-idx="${escCss(tok.diagramIdx)}"]`);
  else if (tok.toggleGroup) next = panelEl.querySelector(`tr[data-toggle-group="${escCss(tok.toggleGroup)}"] .tree-group-toggle`);
  else if (tok.inspIndex >= 0) {
    const insp = panelEl.querySelector(".inspector-pane");
    if (insp) next = [...insp.querySelectorAll(FOCUSABLE_SEL)][tok.inspIndex] || null;
  }
  if (next && typeof next.focus === "function") {
    try { next.focus({ preventScroll: true }); } catch { next.focus(); }
    if (tok.selStart !== null && typeof next.setSelectionRange === "function") {
      try { next.setSelectionRange(tok.selStart, tok.selEnd ?? tok.selStart); } catch { /* non-text input */ }
    }
  }
}

export function bindKeyboardAndHover(uiState, { renderActiveView, toggleExpandRow, switchView }) {
  document.addEventListener("keydown", (e) => {
    if (e.isComposing || e.keyCode === 229) return;
    const target = e.target;

    if (e.key === "Tab" && uiState.view === "docs" && uiState.docDrawerOpen && typeof window.innerWidth === "number" && window.innerWidth < 1280) {
      const drawer = document.getElementById("doc-drawer");
      const items = drawer ? [...drawer.querySelectorAll(FOCUSABLE_SEL)].filter((el) => el.offsetParent !== null) : [];
      if (items.length > 0) {
        const first = items[0], last = items[items.length - 1];
        if (e.shiftKey && (target === first || !drawer.contains(target))) {
          e.preventDefault(); last.focus(); return;
        }
        if (!e.shiftKey && (target === last || !drawer.contains(target))) {
          e.preventDefault(); first.focus(); return;
        }
      }
    }

    if (e.key === "Escape") {
      if (closeMoreMenuWithFocus()) return;
      if (uiState.docDrawerOpen) {
        uiState.docDrawerOpen = false;
        uiState.docDrawerTouched = true;
        renderActiveView();
        document.getElementById("btn-doc-drawer")?.focus?.();
        return;
      }
      if (target?.closest?.(".inspector-pane") && uiState.expandedKey) {
        document.querySelector(`#view-${uiState.view} tr[data-expand-key="${escCss(uiState.expandedKey)}"]`)?.focus?.();
      }
      return;
    }

    if ((e.key === "ArrowDown" || e.key === "ArrowUp") && target?.closest?.("#more-menu")) {
      const items = [...document.querySelectorAll('#more-menu [role="menuitem"]:not(:disabled)')];
      const idx = items.indexOf(target);
      if (items.length > 0) {
        e.preventDefault();
        items[(idx + (e.key === "ArrowDown" ? 1 : items.length - 1)) % items.length]?.focus?.();
      }
      return;
    }

    if ((e.metaKey || e.ctrlKey) && e.key === "Enter" && target?.dataset?.blockerDraft) {
      e.preventDefault();
      const tid = target.dataset.blockerDraft;
      const scope = target.closest(".inline-expand-card") || document;
      scope.querySelector(`[data-submit-blocker="${escCss(tid)}"]`)?.click();
      return;
    }

    if ((e.key === "ArrowRight" || e.key === "ArrowLeft") && target?.classList?.contains("view-tab")) {
      const tabs = [...document.querySelectorAll("#view-tabs .view-tab")];
      const idx = tabs.indexOf(target);
      if (idx >= 0) {
        e.preventDefault();
        const next = tabs[(idx + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
        if (next?.dataset?.view) switchView(next.dataset.view, true);
        next?.focus?.();
      }
      return;
    }

    if (e.key === "ArrowRight" && target?.matches?.('tr[data-expand-key][data-expanded="true"]')) {
      const insp = target.closest(".mgmt-split.has-inspector")?.querySelector(".inspector-pane");
      if (insp && getComputedStyle(insp).display !== "none") {
        const firstCtl = insp.querySelector(FOCUSABLE_SEL);
        if (firstCtl) { e.preventDefault(); firstCtl.focus(); return; }
      }
    }

    if ((e.key === "ArrowDown" || e.key === "ArrowUp") && target?.matches?.("tr[data-expand-key]")) {
      const panel = target.closest(".view-panel");
      const rows = panel ? [...panel.querySelectorAll("tr[data-expand-key]")] : [];
      const idx = rows.indexOf(target);
      const next = rows[idx + (e.key === "ArrowDown" ? 1 : -1)];
      if (next) {
        e.preventDefault();
        const insp = panel.querySelector(".mgmt-split.has-inspector .inspector-pane");
        const wideSplit = Boolean(insp && getComputedStyle(insp).display !== "none");
        if (wideSplit) toggleExpandRow(next, true, true);
        else {
          rows.forEach((r) => r.setAttribute("tabindex", r === next ? "0" : "-1"));
          next.focus();
          next.scrollIntoView?.({ block: "nearest" });
        }
      }
      return;
    }

    if (e.key !== "Enter" && e.key !== " ") return;
    if (!target?.closest || target.closest(NATIVE_CONTROLS)) return;
    const expRow = target.closest("tr[data-expand-key]");
    if (expRow) {
      e.preventDefault();
      toggleExpandRow(expRow, true);
      return;
    }
    const actNode = target.closest("tr[data-jump-doc], tr[data-open-domain], .svg-node[tabindex='0'], .sidenote-item[data-anchor-sec]");
    if (actNode) {
      e.preventDefault();
      actNode.dispatchEvent(new MouseEvent("click", { bubbles: true, cancelable: true }));
    }
  });

  document.addEventListener("focusout", (e) => {
    const moreWrap = document.querySelector(".more-wrap");
    const moreMenu = document.getElementById("more-menu");
    if (moreMenu && !moreMenu.hidden && moreWrap && e.relatedTarget && !moreWrap.contains(e.relatedTarget)) {
      moreMenu.hidden = true;
      document.getElementById("btn-more")?.setAttribute("aria-expanded", "false");
    }
  });

  const linkFrom = (e, active) => {
    const h = e.target.closest?.(PROSE_ANCHORS);
    if (h) setSidenoteLinked(h.dataset.sec || h.dataset.secOwner, active);
  };
  document.addEventListener("mouseover", (e) => linkFrom(e, true));
  document.addEventListener("mouseout", (e) => linkFrom(e, false));
}
