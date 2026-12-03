// Role: Race-safe HTTP graph/context/diff client, CSRF write-back POST runner, delayed loading bar, and action toast notices.
// Out of scope: uiState navigation history, view rendering (views.js), and DOM event binding (app.js, interactions.js).
// Anchors: spec=ui.perspective-web, docs/design/DESIGN.md, ADR-010, SRC-040

let loadingTimer = null, toastTimer = null, diffAbort = null, diffSeq = 0, ctxSeq = 0;

export function setTopbarLoading(active) {
  clearTimeout(loadingTimer);
  const bar = document.getElementById("topbar");
  if (!bar) return;
  if (!active) {
    bar.dataset.loading = "false";
    return;
  }
  loadingTimer = setTimeout(() => { bar.dataset.loading = "true"; }, 150);
}

export function getCsrfToken(uiState) {
  return uiState.graph?.csrf_token || document.querySelector('meta[name="project-csrf"]')?.content || "";
}

export async function fetchContextLazy(uiState, query, onLoaded) {
  if (!query || uiState.contextCache[query] || uiState.staticMode) return;
  const seq = ++ctxSeq;
  setTopbarLoading(true);
  try {
    const res = await fetch(`/api/context?q=${encodeURIComponent(query)}`);
    if (res.ok) {
      uiState.contextCache[query] = await res.json();
      if (onLoaded) onLoaded(query);
    }
  } catch {
    /* fallback to graph context_packs */
  }
  if (seq === ctxSeq) setTopbarLoading(false);
}

export async function fetchDiff(uiState) {
  if (uiState.staticMode) return;
  if (diffAbort) diffAbort.abort();
  const ctl = typeof AbortController !== "undefined" ? new AbortController() : null;
  diffAbort = ctl;
  const seq = ++diffSeq;
  const qs = uiState.diffBase ? `?base=${encodeURIComponent(uiState.diffBase)}&target=HEAD` : "";
  try {
    const res = await fetch(`/api/diff${qs}`, ctl ? { signal: ctl.signal } : undefined);
    if (seq !== diffSeq) return;
    if (res.ok) {
      uiState.diff = await res.json();
      uiState.diffError = "";
    } else {
      uiState.diffError = `HTTP ${res.status}`;
    }
  } catch (err) {
    if (err?.name !== "AbortError" && seq === diffSeq) uiState.diffError = err?.message || String(err);
  }
}

export function showNotice(uiState, msg, isOk = false, inlineId = "") {
  uiState.noticeMsg = msg || "";
  if (inlineId) {
    const el = document.getElementById(inlineId);
    if (el) {
      el.textContent = msg || "";
      el.hidden = !msg;
    }
  }
  const tel = document.getElementById("status-telemetry");
  if (tel && msg) tel.textContent = msg;
  const toast = document.getElementById("action-toast");
  if (!toast) return;
  if (!msg) {
    toast.hidden = true;
    return;
  }
  toast.textContent = msg;
  toast.classList.toggle("is-ok", Boolean(isOk));
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.hidden = true;
    uiState.noticeMsg = "";
    const curTel = document.getElementById("status-telemetry");
    if (curTel) curTel.textContent = uiState._statusRight || "";
  }, isOk ? 2800 : 5000);
}

export async function postAction(uiState, url, body, { onRender, onSuccess, inlineErrId = "" } = {}) {
  if (uiState.staticMode || uiState.isRefreshing) return;
  uiState.isRefreshing = true;
  setTopbarLoading(true);
  if (onRender) onRender();
  let failMsg = "";
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", "X-Project-Token": getCsrfToken(uiState) },
      body: JSON.stringify(body || {}),
    });
    const out = await res.json();
    if (!res.ok || (out?.ok === false && !out?.result)) throw new Error(out?.error || `HTTP ${res.status}`);
    if (onSuccess) onSuccess(out);
    const gr = await fetch("/api/graph");
    if (gr.ok) uiState.graph = await gr.json();
    await fetchDiff(uiState);
  } catch (err) {
    failMsg = err?.message || String(err);
  } finally {
    uiState.isRefreshing = false;
    setTopbarLoading(false);
    if (onRender) onRender();
    if (failMsg) showNotice(uiState, failMsg, false, inlineErrId);
  }
}
