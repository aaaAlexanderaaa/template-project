// Role: Bidirectional URL query/hash state synchronization and cross-view return history stack.
// Out of scope: HTML view rendering (views.js), network IO (api_client.js), and keyboard event bindings (interactions.js).
// Anchors: spec=ui.perspective-web, docs/design/DESIGN.md, ADR-010, SRC-040

const VALID_VIEWS = new Set(["overview", "boundaries", "roadmap", "docs"]);
const VALID_BMODES = new Set(["matrix", "map", "findings"]);
const VALID_RMODES = new Set(["tasks", "trace", "diff"]);

export function parseUrlIntoState(uiState, defaultLang = "zh", defaultDocPath = "") {
  const loc = typeof window !== "undefined" ? window.location : null;
  let rawSearch = "";
  let rawHash = "";
  if (loc) {
    const hashStr = typeof loc.hash === "string" ? loc.hash : "";
    if (hashStr.startsWith("#?")) {
      const afterQ = hashStr.slice(2);
      const fragIdx = afterQ.indexOf("#");
      rawSearch = fragIdx >= 0 ? afterQ.slice(0, fragIdx) : afterQ;
      rawHash = fragIdx >= 0 ? afterQ.slice(fragIdx + 1) : "";
    } else {
      rawSearch = typeof loc.search === "string" ? loc.search : "";
      rawHash = hashStr.replace(/^#/, "");
    }
  }
  const sp = new URLSearchParams(rawSearch);
  const v = sp.get("view");
  uiState.view = v && VALID_VIEWS.has(v) ? v : "overview";
  const lg = sp.get("lang");
  uiState.lang = lg === "zh" || lg === "en" ? lg : defaultLang;
  const bm = sp.get("bmode");
  uiState.boundarySubMode = bm && VALID_BMODES.has(bm) ? bm : "matrix";
  uiState.boundaryDomain = sp.get("dom") || "";
  uiState.boundaryOnlyIssues = sp.get("issues") === "1";
  const rm = sp.get("rmode");
  uiState.roadmapSubMode = rm && VALID_RMODES.has(rm) ? rm : "tasks";
  uiState.roadmapState = sp.get("rstate") || "";
  uiState.roadmapArchived = sp.get("arch") === "1";
  uiState.roadmapSwimlane = sp.get("swim") === "1";
  uiState.diffBase = sp.get("base") || "";
  uiState.selectedDocPath = sp.get("doc") || defaultDocPath || "";
  uiState.expandedKey = sp.get("sel") || "";
  const diag = Number(sp.get("diag") || 0);
  uiState.overviewDiagramIdx = Number.isFinite(diag) && diag >= 0 ? diag : 0;
  if (uiState.view === "docs" && typeof window !== "undefined" && typeof window.innerWidth === "number" && window.innerWidth >= 1280 && !uiState.docDrawerTouched) {
    uiState.docDrawerOpen = true;
  }
  return rawHash;
}

export function syncStateToUrl(uiState, defaultLang = "zh", push = false, fragment = "") {
  const hist = typeof window !== "undefined" ? window.history : null;
  const loc = typeof window !== "undefined" ? window.location : null;
  if (!hist || !loc || typeof hist.replaceState !== "function") return;
  const sp = new URLSearchParams();
  if (uiState.view && uiState.view !== "overview") sp.set("view", uiState.view);
  if (uiState.lang && uiState.lang !== defaultLang) sp.set("lang", uiState.lang);
  if (uiState.view === "overview" && uiState.overviewDiagramIdx > 0) sp.set("diag", String(uiState.overviewDiagramIdx));
  if (uiState.view === "boundaries") {
    if (uiState.boundarySubMode !== "matrix") sp.set("bmode", uiState.boundarySubMode);
    if (uiState.boundaryDomain) sp.set("dom", uiState.boundaryDomain);
    if (uiState.boundaryOnlyIssues) sp.set("issues", "1");
  }
  if (uiState.view === "roadmap") {
    if (uiState.roadmapSubMode !== "tasks") sp.set("rmode", uiState.roadmapSubMode);
    if (uiState.roadmapState) sp.set("rstate", uiState.roadmapState);
    if (uiState.roadmapArchived) sp.set("arch", "1");
    if (uiState.roadmapSwimlane) sp.set("swim", "1");
    if (uiState.diffBase) sp.set("base", uiState.diffBase);
  }
  if (uiState.view === "docs" && uiState.selectedDocPath) sp.set("doc", uiState.selectedDocPath);
  if (uiState.expandedKey) sp.set("sel", uiState.expandedKey);

  const qs = sp.toString();
  const cleanFrag = fragment ? fragment.replace(/^#/, "") : "";
  const hashPart = cleanFrag ? `#${cleanFrag}` : "";
  const isFile = loc.protocol === "file:";
  const basePath = loc.pathname || (isFile ? "" : "/");
  const nextUrl = isFile
    ? (qs ? `${basePath}#?${qs}${hashPart}` : `${basePath}${hashPart}`)
    : `${basePath}${qs ? `?${qs}` : ""}${hashPart}`;
  const curUrl = `${loc.pathname || ""}${loc.search || ""}${loc.hash || ""}`;
  if (nextUrl === curUrl) return;
  try {
    if (push && typeof hist.pushState === "function") hist.pushState(null, "", nextUrl);
    else hist.replaceState(null, "", nextUrl);
  } catch { /* ignore sandboxed file:// history restrictions */ }
}

export function captureNavSnapshot(uiState, label) {
  const bndScroll = typeof document !== "undefined" ? document.getElementById("boundaries-scroll")?.scrollTop || 0 : 0;
  const rmScroll = typeof document !== "undefined" ? document.getElementById("roadmap-scroll")?.scrollTop || 0 : 0;
  const winY = typeof window !== "undefined" ? window.scrollY || 0 : 0;
  return {
    label: label || uiState.view,
    view: uiState.view,
    boundarySubMode: uiState.boundarySubMode,
    boundaryDomain: uiState.boundaryDomain,
    boundaryOnlyIssues: uiState.boundaryOnlyIssues,
    roadmapSubMode: uiState.roadmapSubMode,
    roadmapState: uiState.roadmapState,
    roadmapArchived: uiState.roadmapArchived,
    selectedDocPath: uiState.selectedDocPath,
    expandedKey: uiState.expandedKey,
    winY,
    bndScroll,
    rmScroll,
  };
}

export function restoreNavSnapshot(uiState, snap) {
  if (!snap) return;
  uiState.view = snap.view;
  uiState.boundarySubMode = snap.boundarySubMode;
  uiState.boundaryDomain = snap.boundaryDomain;
  uiState.boundaryOnlyIssues = snap.boundaryOnlyIssues;
  uiState.roadmapSubMode = snap.roadmapSubMode;
  uiState.roadmapState = snap.roadmapState;
  uiState.roadmapArchived = snap.roadmapArchived;
  uiState.selectedDocPath = snap.selectedDocPath;
  uiState.expandedKey = snap.expandedKey;
}
