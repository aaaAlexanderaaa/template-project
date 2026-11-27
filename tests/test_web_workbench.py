# Role: Tests Project Overview web workbench views, URL state, contrast, SVG renderers, standalone IIFE boot, and scale constraints.
# Out of scope: HTTP socket routes and CLI command integration (covered by test_project_cli_and_server.py).
# Anchors: spec=ui.perspective-web, SRC-014, SRC-016, SRC-019, SRC-022, SRC-040

from __future__ import annotations

import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from projectlib.briefing_pack import serialize_perspective_payload  # noqa: E402
from projectlib.loader import load_project_graph  # noqa: E402
from projectlib.server import export_standalone_html  # noqa: E402


def _collect_python_rule_ids() -> set[str]:
    """Extract all static `rule_id` string literals emitted across scripts/projectlib."""
    rule_ids: set[str] = set()
    for py_file in sorted((SCRIPTS_DIR / "projectlib").glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Dict):
                for k, v in zip(node.keys, node.values):
                    if isinstance(k, ast.Constant) and k.value == "rule_id" and isinstance(v, ast.Constant) and isinstance(v.value, str):
                        rule_ids.add(v.value)
            elif isinstance(node, ast.keyword) and node.arg == "rule_id" and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                rule_ids.add(node.value.value)
            elif isinstance(node, ast.Call):
                fn = node.func
                fname = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else "")
                if fname in ("emit", "ValidationFinding") and node.args:
                    arg0 = node.args[0]
                    if isinstance(arg0, ast.Constant) and isinstance(arg0.value, str):
                        rule_ids.add(arg0.value)
    return rule_ids


class WebWorkbenchTests(unittest.TestCase):
    def test_svg_chart_renderers_produce_clean_markup_on_real_graph(self) -> None:
        if not shutil.which("node"):
            self.skipTest("node binary not available")
        payload = serialize_perspective_payload(load_project_graph(ROOT))
        self.assertEqual(payload["project"]["web_default_lang"], "zh")
        self.assertIn("initial_diff", payload)
        js_src_dir = ROOT / "scripts" / "projectlib" / "web" / "js"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "package.json").write_text('{"type": "module"}\n', encoding="utf-8")
            for js_file in js_src_dir.glob("*.js"):
                shutil.copy2(js_file, tmp_path / js_file.name)
            script = f"""
import {{ renderTimelineSvg, renderProvenanceSvg, renderDomainMapSvg, renderModuleMapSvg }} from "./charts.js";
import {{ renderMermaidSvg }} from "./diagrams.js";
import {{ renderDocReader, renderDirectoryDrawer, renderModuleDetail, renderTraceDetail }} from "./drawer.js";
import {{ trDiffDomain }} from "./i18n.js";

const data = {json.dumps(payload, ensure_ascii=False)};
const els = new Map();
globalThis.document = {{
  getElementById(id) {{
    if (!els.has(id)) els.set(id, {{ textContent: "", innerHTML: "", classList: {{ remove() {{}}, add() {{}} }}, focus() {{}} }});
    return els.get(id);
  }}
}};

const outputs = [];
const record = (label, text) => {{
  const s = String(text || "");
  for (const bad of ["[object Object]", "undefined", "NaN", "svg-edge-violation", "0 条越界"]) {{
    if (s.includes(bad)) throw new Error(label + " leaked " + bad + ": " + s.slice(0, 240));
  }}
  outputs.push(s);
}};

const tlZh = renderTimelineSvg(data, "zh");
record("timeline-zh", tlZh);
record("timeline-en", renderTimelineSvg(data, "en"));
if (!tlZh.includes("svg-box-focus")) throw new Error("Timeline missing svg-box-focus for current ADR");
const tlVb = tlZh.match(/viewBox="0 0 (\\d+) (\\d+)"/);
if (!tlVb || Number(tlVb[1]) > 800) throw new Error("Timeline SVG too wide for readable scale: " + (tlVb && tlVb[1]));
if (tlZh.includes("`")) throw new Error("Timeline leaked raw markdown backticks");
if (trDiffDomain("zh", "Shared Docs & Config") !== "共享文档与配置") throw new Error("Shared Docs & Config zh mismatch");
const adr5Node = data.provenance_nodes.find((n) => n.id === "ADR-005");
if (!adr5Node) throw new Error("Missing ADR-005 provenance node");
const adr5Svg = renderProvenanceSvg(adr5Node, "zh");
const vbM = adr5Svg.match(/viewBox="0 0 (\\d+) (\\d+)"/);
if (!vbM || Number(vbM[2]) >= 900) throw new Error("ADR-005 provenance SVG too tall: " + (vbM && vbM[2]));
const doneNode = data.provenance_nodes.find((n) => (n.trace?.verified_done_count || 0) > 0);
if (!doneNode || !renderProvenanceSvg(doneNode, "zh").includes('data-jump-done-tasks="1"')) throw new Error("Provenance done summary box missing jump-done-tasks attribute");
const domZh = renderDomainMapSvg(data.domains, data.domain_edges, "zh");
const domEn = renderDomainMapSvg(data.domains, data.domain_edges, "en");
record("domainMap-zh", domZh);
record("domainMap-en", domEn);
if (!domZh.includes("svg-box-sage") || !domZh.includes("<marker") || !domZh.includes("marker-end=") || !domEn.includes("lines")) {{
  throw new Error("Domain map missing sage highlight, arrows, or lines LOC");
}}
for (const d of data.domains) {{
  const locStr = String(d.loc || 0);
  if (!domZh.includes(locStr) || !domEn.includes(locStr)) throw new Error("Domain map chopped LOC for " + d.id);
}}
if (domEn.includes(">Engineering Contract<") || domEn.includes(">Document &amp; Code Grap<")) {{
  throw new Error("Domain map broke English word mid-token: " + domEn);
}}
if (/>行<\\/text>/.test(domZh)) throw new Error("Domain map wrapped orphan 行: " + domZh);

for (const dom of data.domains) {{
  for (const lang of ["zh", "en"]) {{
    const modSvg = renderModuleMapSvg(dom, lang);
    record(`modMap:${{dom.id}}:${{lang}}`, modSvg);
    if (!modSvg.includes("<svg")) throw new Error("Module map missing <svg: " + dom.id);
    if (/<text[^>]*>[^<]*`/.test(modSvg)) throw new Error("Module map leaked raw backticks: " + dom.id);
    for (const m of dom.modules || []) {{
      if (!modSvg.includes(String(m.loc || 0))) throw new Error("Module map chopped LOC for " + m.id);
    }}
    if (dom.id === "discipline" && !modSvg.includes("skills")) throw new Error("Module map chopped discipline.guides-and-skills");
    if (dom.id === "graph-engine" && !modSvg.includes(" Q ")) throw new Error("graph-engine skip-column edge did not bypass middle column");
  }}
}}
for (const pn of data.provenance_nodes) {{
  const pSvg = renderProvenanceSvg(pn, "zh");
  record("provSvg:" + pn.id, pSvg);
  if (pn.id === "ADR-002" && !pSvg.includes("and work queues")) throw new Error("ADR-002 provenance dropped trailing text");
  renderTraceDetail(pn.id, data, "zh");
  record("traceDrawer:" + pn.id, els.get("drawer-body").innerHTML);
}}
for (const modId of Object.keys(data.capsules)) {{
  renderModuleDetail(modId, data, "zh");
  record("modDrawer:" + modId, els.get("drawer-body").innerHTML);
}}
const docsMap = new Map(data.repo_docs.map((d) => [d.path, d]));
for (const doc of data.repo_docs) {{
  renderDocReader(doc, "zh");
  const body = els.get("drawer-body").innerHTML;
  record("docReader:" + doc.path, body);
  if (doc.path.endsWith(".toml") && !body.includes('<pre class="log-pre"><code>')) {{
    throw new Error("TOML doc missing raw code block: " + doc.path);
  }}
  if (doc.path === "docs/README.md") {{
    if (body.includes("<!-- required-reading") || body.includes("**plain,")) throw new Error("docs/README.md leaked comment or broken bold");
    if (!body.includes('id="language-standard"')) throw new Error("docs/README.md missing required-reading fragment anchor");
    if (!body.includes("<strong>plain, direct English</strong>") || !body.includes("<ol") || !body.includes("<ul><li>")) {{
      throw new Error("docs/README.md missing nested list or bold formatting");
    }}
  }}
}}
for (const dir of data.directory_map) {{
  renderDirectoryDrawer(dir, docsMap, "zh");
  record("dirDrawer:" + dir.path, els.get("drawer-body").innerHTML);
}}

let seqChecked = false, archChecked = false, engineLayerChecked = false;
for (const m of [...(data.system_mermaids || []), ...data.domains.flatMap((d) => d.mermaids || [])]) {{
  const mSvg = renderMermaidSvg(m.code, "zh");
  record("mermaid:" + m.source, mSvg);
  if (!mSvg.includes("<svg")) throw new Error("Mermaid missing <svg: " + m.source);
  if ((m.source || "").includes("exemplar-checkout.md")) {{
    seqChecked = true;
    if ((mSvg.match(/<line /g) || []).length !== 3 || !mSvg.includes("svg-edge-dashed")) throw new Error("Bad checkout sequence SVG");
  }}
  if ((m.source || "").includes("ARCHITECTURE.md") && m.code.includes("Review -->|Needs Product Choice| Owner")) {{
    archChecked = true;
    const ownerRect = mSvg.match(/<g><title>Owner Goal &amp; Verbatim Quotes \\(docs\\/sources\\.toml\\)<\\/title><rect x="([^"]+)" y="([^"]+)" width="([^"]+)" height="([^"]+)"/);
    const dashedPaths = [...mSvg.matchAll(/<path d="([^"]+)" class="svg-edge-dashed"/g)].map((x) => x[1]);
    if (!ownerRect || dashedPaths.length === 0) throw new Error("Missing Owner rect or dashed back-edge in ARCHITECTURE.md#1");
    const [rx] = ownerRect.slice(1).map(Number);
    const minX = Math.min(...dashedPaths.map((p) => Math.min(...[...p.matchAll(/[MLQ]\\s*(-?\\d+(?:\\.\\d+)?)\\s+(-?\\d+(?:\\.\\d+)?)/g)].map((x) => Number(x[1])))));
    if (minX >= rx) throw new Error("Back-edge did not route outside col-0 gutter");
  }}
  if ((m.source || "").includes("docs/specs/graph-engine/README.md") && m.code.includes("CLI --> Core")) {{
    engineLayerChecked = true;
    const packRect = mSvg.match(/<g><title>context_pack, briefing_pack, server &amp; toml_writer<\\/title><rect x="([^"]+)" y="([^"]+)" width="([^"]+)"/);
    if (!packRect) throw new Error("Missing Pack rect in graph-engine/README.md");
    const packRight = Number(packRect[1]) + Number(packRect[3]);
    const maxX = Math.max(...[...mSvg.matchAll(/[MLQ]\\s*(-?\\d+(?:\\.\\d+)?)\\s+(-?\\d+(?:\\.\\d+)?)/g)].map((x) => Number(x[1])));
    if (maxX <= packRight) throw new Error("CLI-->Core did not route outside Pack");
  }}
}}
if (!seqChecked || !archChecked || !engineLayerChecked) throw new Error("Expected Mermaid diagrams missing from payload");
console.log("SVG_OK:" + outputs.length);
"""
            (tmp_path / "verify.mjs").write_text(script, encoding="utf-8")
            proc = subprocess.run(["node", "verify.mjs"], cwd=tmp_path, capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("SVG_OK:", proc.stdout)

    def test_text_ink_tokens_meet_wcag_aa_contrast(self) -> None:
        """Best-practice layer outranks preferences: text inks need >= 4.5:1 on canvas and platter."""

        def luminance(hex_color: str) -> float:
            h = hex_color.lstrip("#")
            channels = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
            lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
            return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

        def contrast(a: str, b: str) -> float:
            hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
            return (hi + 0.05) / (lo + 0.05)

        for token_file in (
            ROOT / "scripts" / "projectlib" / "web" / "styles" / "tokens.css",
            ROOT / "examples" / "reference-app" / "shared" / "styles" / "tokens.css",
        ):
            css = token_file.read_text(encoding="utf-8")
            tokens = {m.group(1): m.group(2) for m in re.finditer(r"--([\w-]+):\s*(#[0-9A-Fa-f]{6})\s*;", css)}
            for bg in ("bg-canvas", "bg-platter"):
                for ink in ("ink-primary", "ink-secondary", "ink-tertiary"):
                    ratio = contrast(tokens[ink], tokens[bg])
                    self.assertGreaterEqual(
                        ratio, 4.5, f"{token_file.name}: --{ink} on --{bg} is {ratio:.2f}:1, below WCAG AA 4.5:1"
                    )
                border_ratio = contrast(tokens["control-border"], tokens[bg])
                self.assertGreaterEqual(
                    border_ratio, 3.0, f"{token_file.name}: --control-border on --{bg} is {border_ratio:.2f}:1, below WCAG AA 3:1"
                )

        # Tinted row backgrounds in the web overview: composite the rgba token over the white platter, then measure.
        web_css = (ROOT / "scripts" / "projectlib" / "web" / "styles" / "tokens.css").read_text(encoding="utf-8")
        web_tokens = {m.group(1): m.group(2) for m in re.finditer(r"--([\w-]+):\s*(#[0-9A-Fa-f]{6})\s*;", web_css)}
        rgba_tokens = {
            m.group(1): (int(m.group(2)), int(m.group(3)), int(m.group(4)), float(m.group(5)))
            for m in re.finditer(r"--([\w-]+):\s*rgba\((\d+),\s*(\d+),\s*(\d+),\s*([\d.]+)\)\s*;", web_css)
        }

        def over_platter(name: str) -> str:
            r, g, b, a = rgba_tokens[name]
            base = web_tokens["bg-platter"].lstrip("#")
            br, bgc, bb = (int(base[i : i + 2], 16) for i in (0, 2, 4))
            mix = [round(c * a + p * (1 - a)) for c, p in ((r, br), (g, bgc), (b, bb))]
            return "#" + "".join(f"{v:02X}" for v in mix)

        for tint, inks in (
            ("bg-subtle-hover", ("ink-primary", "ink-secondary", "ink-tertiary")),
            ("highlight-wash", ("ink-primary", "ink-secondary")),
        ):
            bg_hex = over_platter(tint)
            for ink in inks:
                ratio = contrast(web_tokens[ink], bg_hex)
                self.assertGreaterEqual(ratio, 4.5, f"--{ink} on --{tint} is {ratio:.2f}:1, below WCAG AA 4.5:1")
        # Tertiary ink falls below 4.5:1 on the expanded-row wash, so expanded rows must switch it to secondary ink.
        self.assertLess(contrast(web_tokens["ink-tertiary"], over_platter("highlight-wash")), 4.5)
        self.assertGreaterEqual(contrast(web_tokens["line-strong"], web_tokens["bg-canvas"]), 3.0)
        self.assertGreaterEqual(contrast(web_tokens["ink-secondary"], web_tokens["svg-node-tint"]), 4.5)
        tables_css = (ROOT / "scripts" / "projectlib" / "web" / "styles" / "tables-and-inline.css").read_text(encoding="utf-8")
        self.assertRegex(tables_css, r'\.data-row\[data-expanded="true"\] \.tertiary\s*\{\s*color: var\(--ink-secondary\)')

    def test_web_views_scale_bundle_and_calm_platter_constraints(self) -> None:
        web_dir = ROOT / "scripts" / "projectlib" / "web"
        css_files = sorted((web_dir / "styles").glob("*.css"))
        js_files = sorted((web_dir / "js").glob("*.js"))
        self.assertTrue(css_files and js_files)
        for cf in css_files:
            lines = cf.read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(len(lines), 300, f"{cf.name} exceeds 300 lines ({len(lines)})")
        for jf in js_files:
            lines = jf.read_text(encoding="utf-8").splitlines()
            self.assertLessEqual(len(lines), 500, f"{jf.name} exceeds 500 lines ({len(lines)})")

        index_html = (web_dir / "index.html").read_text(encoding="utf-8")
        self.assertNotIn('style="', index_html)
        all_css = "\n".join(cf.read_text(encoding="utf-8") for cf in css_files)
        for req in ("--bg-canvas: #F5F5F7", "--bg-platter: #FFFFFF", "--topbar-height: 32px", "--statusbar-height: 28px", "@container workspace", "scrollbar-gutter: stable", "tabular-nums", ":focus-visible", "prefers-reduced-motion"):
            self.assertIn(req, all_css)
        all_js = "\n".join(jf.read_text(encoding="utf-8") for jf in js_files)
        self.assertIn('tabindex="0"', all_js)
        self.assertIn('e.key === "Escape"', all_js)
        # The static snapshot concatenates JS_BUNDLE_ORDER; every module file must be listed or it silently drops out.
        from projectlib.server import JS_BUNDLE_ORDER
        self.assertEqual(sorted(JS_BUNDLE_ORDER), sorted(jf.name for jf in js_files))
        self.assertEqual(JS_BUNDLE_ORDER[-1], "app.js")
        from projectlib.server import STYLE_FILES
        self.assertEqual(sorted(STYLE_FILES), sorted(cf.name for cf in css_files))
        for name in STYLE_FILES:
            self.assertIn(f'href="/styles/{name}"', index_html)

        stripped_css = re.sub(r"/\*.*?\*/", "", all_css, flags=re.S)
        for banned in (r"border-left:\s*[34]px", r"linear-gradient", r"#000000", r"translateY\(-"):
            self.assertIsNone(re.search(banned, stripped_css), f"Banned CSS rule matched: {banned}")
        for m in re.finditer(r"\.data-table\s*\{([^}]*)\}", stripped_css):
            self.assertNotIn("overflow-x: auto", m.group(1))

        if not shutil.which("node"):
            self.skipTest("node binary not available")

        rule_ids = sorted(_collect_python_rule_ids())
        self.assertGreaterEqual(len(rule_ids), 25)
        graph = load_project_graph(ROOT)
        payload = serialize_perspective_payload(graph)
        ge_dom = next(d for d in payload["domains"] if d["id"] == "graph-engine")
        self.assertTrue(ge_dom["non_goals"], f"Expected non-empty non_goals for graph-engine: {ge_dom}")
        from projectlib.context_pack import build_context_pack
        t204_pack = build_context_pack(graph, "T-204")
        t204_src_ids = [s["id"] for s in t204_pack["verbatim_sources"]]
        self.assertEqual(t204_src_ids[:2], ["SRC-021", "SRC-022"])
        self.assertEqual(payload["project"]["web_default_lang"], "zh")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "package.json").write_text('{"type": "module"}\n', encoding="utf-8")
            for jf in js_files:
                shutil.copy2(jf, tmp_path / jf.name)

            snap_path = export_standalone_html(ROOT, tmp_path / "snap.html")
            snap_html = snap_path.read_text(encoding="utf-8")
            self.assertNotIn('style="', snap_html)
            self.assertNotIn("cdn.jsdelivr.net", snap_html)
            self.assertNotIn('<script type="module"', snap_html)
            script_match = re.findall(r"<script>\n?(.*?)\n?</script>", snap_html, flags=re.S)
            self.assertGreaterEqual(len(script_match), 2)
            iife_code = script_match[-1]

            base_state = {
                "lang": "zh", "view": "overview", "overviewDiagramIdx": 0, "boundarySubMode": "matrix",
                "boundaryDomain": "", "boundaryOnlyIssues": False, "roadmapSubMode": "tasks", "roadmapState": "",
                "roadmapArchived": False, "roadmapSwimlane": False, "selectedDocPath": "AGENTS.md",
                "docDrawerOpen": False, "docDrawerTab": "tree", "docQuery": "", "docCategory": "all",
                "expandedKey": "", "contextCache": {}, "diffBase": "", "jumpHistory": [], "noticeMsg": "",
                "isRefreshing": False, "staticMode": False,
            }
            verify_js = f"""
import vm from "node:vm";
import {{ trRuleId, trDiffDomain }} from "./i18n.js";
import {{ parseUrlIntoState, syncStateToUrl }} from "./url_state.js";
import {{ renderMarkdownToHtml }} from "./markdown.js";
import {{ extractMarkdownHeadings, renderDocContentAndSidenotes, buildDocDrawerResultsHtml, extractArchitectureHighlights, taskPackFromGraph }} from "./drawer.js";
import {{ renderOverviewView, renderBoundariesView, renderRoadmapView, renderDocsView }} from "./views.js";

const data = {json.dumps(payload, ensure_ascii=False)};
const baseState = {json.dumps(base_state, ensure_ascii=False)};
const allRuleIds = {json.dumps(rule_ids)};
const docPackFixture = {json.dumps(build_context_pack(graph, "docs/work.toml"), ensure_ascii=False)};

const archHigh = extractArchitectureHighlights(data.project.architecture_markdown);
if (archHigh.length !== 5 || archHigh.some((x) => !x.summary)) {{
  throw new Error("Expected 5 non-empty ARCHITECTURE.md highlights: " + JSON.stringify(archHigh));
}}
if (archHigh.some((x) => x.summary.includes("(SRC-)") || x.summary.includes("AI c…"))) {{
  throw new Error("ARCHITECTURE.md highlights corrupted SRC-* or cut mid-word: " + JSON.stringify(archHigh));
}}
if (!renderMarkdownToHtml("Write `<!-- required-reading: task-context -->` here.", null, "docs/README.md").includes("required-reading: task-context")) {{
  throw new Error("Backticked HTML comment was stripped");
}}
const cmHtml = renderMarkdownToHtml("# Heading 1 <!-- hidden -->\\n\\nParagraph with <!-- mid\\nmulti --> text.", null, "docs/README.md");
const cmHeads = extractMarkdownHeadings("# Heading 1 <!-- hidden -->\\n\\nParagraph");
if (cmHeads[0]?.slug !== "heading-1" || cmHeads[0]?.text !== "Heading 1" || !cmHtml.includes('data-sec-slug="heading-1"') || cmHtml.includes("multi")) {{
  throw new Error("Inline/multiline comment mismatch: " + JSON.stringify(cmHeads) + " / " + cmHtml);
}}
const fndGraph = {{ ...data, findings: [{{ rule_id: "custom:no_direct_sql", severity: "error", path: "docs/work.toml", line: 0, message: "Bad work ref", module: "", domain: "" }}] }};
const fndOut = renderBoundariesView(fndGraph, {{ ...baseState, lang: "zh", boundarySubMode: "findings", expandedKey: "bnd-fnd::0", contextCache: {{ "docs/work.toml": docPackFixture }} }});
if (fndOut.html.includes("<strong></strong>") || fndOut.html.includes("docs/work.toml:0") || !fndOut.html.includes("Bad work ref") || fndOut.html.includes("custom:") || fndOut.html.includes("_sql")) {{
  throw new Error("Non-module finding expand regression: " + fndOut.html);
}}
const rmEntry = data.repo_docs.find((d) => d.path === "README.md");
if (!rmEntry || rmEntry.title.includes("`") || rmEntry.summary.includes("请查看 README_CN")) {{
  throw new Error("README metadata regression: " + JSON.stringify(rmEntry));
}}
const t204Ms = data.domains.flatMap((d) => d.now_milestones || []).find((m) => (m.tasks || []).some((t) => t.id === "T-204"));
const t204Obj = t204Ms?.tasks.find((t) => t.id === "T-204");
const t204Pack = taskPackFromGraph(data, data.domains.find((d) => d.id === "perspective-ui"), t204Ms, t204Obj);
if (t204Pack.verbatim_sources[0]?.id !== "SRC-021" || t204Pack.verbatim_sources[1]?.id !== "SRC-022") {{
  throw new Error("Expected taskPackFromGraph T-204 SRC-021/SRC-022 first");
}}

for (const rid of allRuleIds) {{
  for (const lang of ["zh", "en"]) {{
    const txt = trRuleId(lang, rid);
    if (!txt || txt.includes("_")) throw new Error(`trRuleId(${{lang}}, ${{rid}}) returned raw snake_case: ${{txt}}`);
  }}
}}

function checkOut(label, res, lang) {{
  const html = String(res?.html || "");
  for (const bad of ["[object Object]", "undefined", "NaN"]) {{
    if (html.includes(bad)) throw new Error(label + " leaked " + bad);
  }}
  const withoutQuotes = html.replace(/<div class="quote-box">[\\s\\S]*?<\\/div>/g, " ");
  const visible = withoutQuotes.replace(/<[^>]+>/g, " ");
  for (const rawKey of ["drawerMermaidRaw", "modulesUnit", "tasksUnit", "colTraceImpact", "colTraceLinks", "codeLocLabel", "docLocLabel", "subsystemsTitle", "showCompletedArchived", "docLagUnit", "testRunTitle"]) {{
    if (visible.includes(rawKey)) throw new Error(label + " leaked raw i18n key: " + rawKey);
  }}
  if (lang === "zh") {{
    for (const raw of ["ready_for_check", "not_required", "pending_owner_choice"]) {{
      if (visible.includes(raw)) throw new Error(label + " leaked raw enum in visible text: " + raw);
    }}
  }}
  return html;
}}

for (const doc of data.repo_docs) {{
  if (String(doc.summary || "").startsWith(">")) throw new Error("YAML block chomp leaked into doc summary: " + doc.path + " -> " + doc.summary);
}}
for (const lang of ["zh", "en"]) {{
  const ov = renderOverviewView(data, {{ ...baseState, lang, expandedKey: "ov-dir::docs" }});
  checkOut("overview:" + lang, ov, lang);
  if (!ov.html.includes("overview-h1") || !ov.html.includes("prop-track")) throw new Error("Overview missing h1 or proportional bars");
  if (ov.html.includes("ready-disclosure") && ov.html.indexOf("overview-h1") > ov.html.indexOf("ready-disclosure")) {{
    throw new Error("Overview placed ready-disclosure before h1 hero");
  }}
  const ovBlocked = renderOverviewView({{ ...data, blocked_inbox: [{{ task_id: "T-999", domain_id: "discipline", domain_name: "Discipline", title: "Blocked item", blocker_question: "Which option?", blocker_options: ["A", "B"] }}] }}, {{ ...baseState, lang, expandedKey: "ov-act::T-999" }});
  if (!ovBlocked.html.includes("alert-strip-err") || ovBlocked.html.indexOf("overview-h1") > ovBlocked.html.indexOf("overview-blocked-section")) {{
    throw new Error("Overview placed blocked table before h1 hero or omitted alert-strip-err");
  }}
  for (const bm of ["matrix", "map", "findings"]) {{
    const out = renderBoundariesView(data, {{ ...baseState, lang, boundarySubMode: bm, expandedKey: bm === "matrix" ? "bnd-mod::ui.perspective-web" : "" }});
    checkOut("boundaries:" + bm + ":" + lang, out, lang);
    if (!out.statusLeft.includes("/")) throw new Error("Missing statusLeft ratio in boundaries:" + bm);
  }}
  for (const rm of ["tasks", "trace", "diff"]) {{
    const ek = rm === "tasks" ? "rm-tk::T-204" : (rm === "trace" ? "rm-tr::SRC-022" : "");
    const out = renderRoadmapView(data, {{ ...baseState, lang, roadmapSubMode: rm, expandedKey: ek }});
    checkOut("roadmap:" + rm + ":" + lang, out, lang);
    if (!out.statusLeft.includes("/")) throw new Error("Missing statusLeft ratio in roadmap:" + rm);
    if (rm === "tasks") {{
      const pills = [...out.html.matchAll(/data-rstate="([^"]*)"[^>]*>([^<]+)</g)].map((m) => [m[1], Number(m[2].trim().split(/\\s+/).pop())]);
      const allCnt = pills.find(([k]) => k === "")?.[1] || 0;
      const sum = pills.filter(([k]) => k !== "").reduce((a, [, v]) => a + v, 0);
      if (allCnt <= 0 || sum !== allCnt) throw new Error(`Filter pill sum mismatch: sum=${{sum}} all=${{allCnt}}`);
    }}
  }}
  const specDoc = renderDocsView(data, {{ ...baseState, lang, selectedDocPath: "docs/specs/graph-engine/README.md" }});
  checkOut("docs:" + lang, specDoc, lang);
  if (!specDoc.sidenotes || specDoc.sidenotes.length < 2) throw new Error("Missing rich sidenotes on spec doc");
  const modDoc = renderDocsView(data, {{ ...baseState, lang, selectedDocPath: "docs/specs/perspective-ui/context-pack.md" }});
  checkOut("docs-mod:" + lang, modDoc, lang);
  if (!modDoc.sidenotes || modDoc.sidenotes.length < 3) throw new Error("Missing rich sidenotes on module doc");
  const adrDocEntry = data.repo_docs.find((d) => d.path.includes("ADR-005"));
  if (!adrDocEntry) throw new Error("Missing ADR-005 doc entry");
  const adrDoc = renderDocsView(data, {{ ...baseState, lang, selectedDocPath: adrDocEntry.path }});
  checkOut("docs-adr:" + lang, adrDoc, lang);
  if (!adrDoc.sidenotes || !adrDoc.sidenotes.some((n) => n.id.includes("SRC-022"))) throw new Error("Missing SRC-022 sidenote on ADR-005");
  const htmlDoc = renderDocsView(data, {{ ...baseState, lang, selectedDocPath: "docs/design/frontend-design-options.html" }});
  checkOut("docs-html:" + lang, htmlDoc, lang);
  if (htmlDoc.html.includes("<!doctype") || htmlDoc.html.includes("<style>")) throw new Error("HTML doc leaked raw markup tags");
  const diffWithFiles = renderRoadmapView(data, {{
    ...baseState, lang, roadmapSubMode: "diff",
    diff: {{ domains: [{{ domain: "Shared Docs & Config", files: 1, changed_files: [{{ path: "README.md", added: 3, deleted: 1, status: "modified" }}] }}] }},
  }});
  checkOut("diff-files:" + lang, diffWithFiles, lang);
  if (lang === "zh" && !diffWithFiles.html.includes("共享文档与配置")) throw new Error("Diff view failed to translate Shared Docs & Config");
  const diffErrView = renderRoadmapView(data, {{ ...baseState, lang, roadmapSubMode: "diff", diffError: "HTTP 500" }});
  if (!diffErrView.html.includes("retry-diff") || !diffErrView.html.includes("HTTP 500")) throw new Error("Diff view failed to render error retry banner");
  const trOut = renderRoadmapView(data, {{ ...baseState, lang, roadmapSubMode: "trace" }});
  if (lang === "zh" && (trOut.html.includes("代码与文档规模") || !trOut.html.includes("影响范围"))) throw new Error("Trace header still mismatched");
  if (!trOut.html.includes("dot-accent")) throw new Error("Active ADRs missing dot-accent status color");
  const strNgGraph = {{ ...data, domains: data.domains.map((d) => ({{ ...d, non_goals: "String non-goal A; String non-goal B" }})) }};
  renderOverviewView(strNgGraph, {{ ...baseState, lang }});
  renderDocContentAndSidenotes(data.repo_docs.find((d) => d.path.includes("specs/")), strNgGraph, lang);
  const drawerTree = buildDocDrawerResultsHtml(data, {{ ...baseState, lang, docDrawerTab: "tree", selectedDocPath: "docs/README.md" }});
  if (drawerTree.html.indexOf("ctx-section") > drawerTree.html.indexOf("drawer-cat-group")) {{
    throw new Error("Drawer TOC should render before document category list");
  }}
  if (!drawerTree.html.includes("ADR-010 ·")) throw new Error("Drawer decision list omitted ADR-010 prefix");
}}

// Large-scale synthetic stress graph: 12 domains, 500 tasks across 4 levels/slots, 200 repo_docs
const scaleDomains = [];
let tkSeq = 1;
const slots = ["now_milestones", "next_milestones", "later_milestones", "done_milestones"];
for (let d = 1; d <= 12; d++) {{
  const domId = `dom-${{String(d).padStart(2, "0")}}`;
  const domObj = {{
    id: domId, name: `Subsystem ${{d}}`, stage: d <= 4 ? "stable" : (d <= 8 ? "usable" : "prototype"),
    promise: `Promise ${{d}}`, non_goals: "Out of scope A; Out of scope B", loc: d * 1200, file_count: d * 4,
    violations: d === 3 ? 1 : 0, oversized_files: 0, max_git_lag: d % 3,
    modules: [{{
      id: `${{domId}}.core`, title: `Core ${{d}}`, stage: "usable", summary: `Module ${{d}}`, promise: `Promise ${{d}}`,
      doc_path: `docs/specs/${{domId}}/README.md`, loc: 220, max_loc: 450, file_count: 3,
      depends_on: d > 1 ? [`dom-${{String(d - 1).padStart(2, "0")}}.core`] : [], violations: [],
      files: [{{ path: `src/${{domId}}/core.py`, lines: 180, max_lines: 450 }}],
    }}],
    mermaids: [], now_milestones: [], next_milestones: [], later_milestones: [], done_milestones: [],
  }};
  for (let s = 0; s < 3; s++) {{
    const msId = `M-${{d}}-${{s + 1}}`;
    const tasks = [];
    for (let k = 0; k < 14 && tkSeq <= 500; k++) {{
      const tid = `T-${{String(tkSeq).padStart(3, "0")}}`;
      tasks.push({{
        id: tid, title: `Scale Task ${{tid}}`, depth: (k % 3) + 2,
        state: k % 7 === 0 ? "blocked" : (k % 5 === 0 ? "ready_for_check" : "done"),
        human_check: k % 5 === 0 ? "pending" : "approved", specs: [`${{domId}}.core`], sources: ["SRC-001"], decisions: ["ADR-001"],
      }});
      tkSeq++;
    }}
    if (tasks.length) domObj[slots[s]].push({{ id: msId, name: `Milestone ${{msId}}`, done_tasks: tasks.length, total_tasks: tasks.length, tasks }});
  }}
  scaleDomains.push(domObj);
}}
while (tkSeq <= 500) {{
  const tid = `T-${{String(tkSeq).padStart(3, "0")}}`;
  scaleDomains[0].now_milestones[0].tasks.push({{ id: tid, title: `Extra ${{tid}}`, depth: 4, state: "active", human_check: "not_required", specs: ["dom-01.core"], sources: [], decisions: [] }});
  tkSeq++;
}}
const scaleDocs = Array.from({{ length: 200 }}, (_, i) => ({{
  path: `docs/specs/dom-${{String((i % 12) + 1).padStart(2, "0")}}/doc-${{i + 1}}.md`,
  title: `Scale Doc ${{i + 1}}`, category: "spec", summary: `Doc summary ${{i + 1}}`, line_count: 80 + (i % 60),
  owner_module: `dom-${{String((i % 12) + 1).padStart(2, "0")}}.core`, body_markdown: `# Heading ${{i + 1}}\\n\\nPlain paragraph ${{i + 1}}.`,
}}));
const scaleGraph = {{ ...data, domains: scaleDomains, domain_edges: [], repo_docs: scaleDocs }};
const rmScale = renderRoadmapView(scaleGraph, {{ ...baseState, lang: "zh" }});
if (!rmScale.statusLeft.includes("500 / 500") || !rmScale.statusLeft.includes("项任务") || !rmScale.html.includes("tree-cell-d4")) throw new Error("Scale roadmap check failed: " + rmScale.statusLeft);
renderBoundariesView(scaleGraph, {{ ...baseState, lang: "zh" }});
renderDocsView(scaleGraph, {{ ...baseState, lang: "zh", selectedDocPath: scaleDocs[199].path }});

const urlMock = {{ ...baseState }};
let syncedHref = "";
globalThis.window = {{
  location: {{ protocol: "http:", pathname: "/", search: "?view=boundaries&bmode=findings&dom=discipline&issues=1&sel=bnd-fnd%3A%3A0&lang=en", hash: "#sec-2" }},
  history: {{ replaceState(_s, _t, u) {{ syncedHref = u; }}, pushState(_s, _t, u) {{ syncedHref = u; }} }},
}};
const parsedFrag = parseUrlIntoState(urlMock, "zh", "AGENTS.md");
if (urlMock.view !== "boundaries" || urlMock.boundarySubMode !== "findings" || urlMock.boundaryDomain !== "discipline" || !urlMock.boundaryOnlyIssues || urlMock.expandedKey !== "bnd-fnd::0" || urlMock.lang !== "en" || parsedFrag !== "sec-2") {{
  throw new Error("URL state parse mismatch: " + JSON.stringify(urlMock));
}}
syncStateToUrl(urlMock, "zh", true, "sec-2");
if (!syncedHref.includes("view=boundaries") || !syncedHref.includes("bmode=findings") || !syncedHref.includes("lang=en") || !syncedHref.endsWith("#sec-2")) {{
  throw new Error("URL query sync mismatch: " + syncedHref);
}}
globalThis.window.location = {{ protocol: "http:", pathname: "/", search: "", hash: "" }};
parseUrlIntoState(urlMock, "zh", "AGENTS.md");
if (urlMock.view !== "overview" || urlMock.boundarySubMode !== "matrix" || urlMock.roadmapSubMode !== "tasks" || urlMock.lang !== "zh" || urlMock.selectedDocPath !== "AGENTS.md") {{
  throw new Error("popstate back to root failed to reset omitted defaults: " + JSON.stringify(urlMock));
}}
globalThis.window.location = {{ protocol: "file:", pathname: "/tmp/snap.html", search: "", hash: "" }};
urlMock.view = "docs";
urlMock.selectedDocPath = "README.md";
syncStateToUrl(urlMock, "zh", true, "sec-3");
if (syncedHref !== "/tmp/snap.html#?view=docs&doc=README.md#sec-3") throw new Error("file: URL hash+frag mismatch: " + syncedHref);
globalThis.window.location.hash = "#?view=docs&doc=README.md#sec-3";
if (parseUrlIntoState(urlMock, "zh", "AGENTS.md") !== "sec-3" || urlMock.view !== "docs" || urlMock.selectedDocPath !== "README.md") {{
  throw new Error("file: URL parse failed to recover doc + fragment");
}}
urlMock.view = "overview";
urlMock.expandedKey = "";
syncStateToUrl(urlMock, "zh", false, "");
if (syncedHref !== "/tmp/snap.html") throw new Error("file: overview URL doubled path: " + syncedHref);
const rmDupCheck = renderRoadmapView(scaleGraph, {{ ...baseState, lang: "zh", expandedKey: "rm-tk::T-001" }}).html;
const seenIds = new Set();
for (const m of rmDupCheck.matchAll(/\\bid="([^"]+)"/g)) {{
  if (seenIds.has(m[1])) throw new Error("Duplicate DOM id in master-detail render: " + m[1]);
  seenIds.add(m[1]);
}}

const iifeSrc = {json.dumps(iife_code)};
const domMap = new Map();
const makeEl = (id = "") => ({{
  id, textContent: "", innerHTML: "", hidden: false, disabled: false, title: "", value: "", dataset: {{}},
  options: [{{}}, {{}}, {{}}, {{}}], style: {{}}, classList: {{ toggle() {{}}, add() {{}}, remove() {{}} }},
  setAttribute() {{}}, addEventListener() {{}}, contains() {{ return false; }}, focus() {{}}, querySelector() {{ return null; }}, querySelectorAll() {{ return []; }},
  closest() {{ return null; }}, getBoundingClientRect() {{ return {{ top: 0, bottom: 0, left: 0 }}; }},
}});
for (const eid of ["brand-title", "brand-meta", "tab-overview", "tab-boundaries", "tab-roadmap", "tab-docs", "view-select", "btn-doc-drawer", "btn-run-tests", "btn-mark-reviewed", "btn-lang", "btn-more", "more-menu", "topbar", "doc-drawer", "view-overview", "view-boundaries", "view-roadmap", "view-docs", "statusbar", "status-counts", "status-telemetry", "jump-back-btn"]) {{
  domMap.set(eid, makeEl(eid));
}}
const sandbox = {{
  window: {{ __PERSPECTIVE_DATA__: data, location: {{ reload() {{}} }}, scrollTo() {{}}, addEventListener() {{}} }},
  document: {{
    body: makeEl("body"), addEventListener() {{}},
    getElementById(id) {{ if (!domMap.has(id)) domMap.set(id, makeEl(id)); return domMap.get(id); }},
    querySelector(sel) {{ if (sel.includes("project-csrf")) return {{ content: "tok" }}; return null; }},
    querySelectorAll() {{ return []; }},
  }},
  navigator: {{ clipboard: {{ writeText: async () => {{}} }} }},
  console, setTimeout, clearTimeout,
}};
sandbox.window.window = sandbox.window;
vm.runInNewContext(iifeSrc, sandbox);
if (!domMap.get("btn-run-tests").disabled || !domMap.get("btn-mark-reviewed").disabled || domMap.get("btn-doc-drawer").disabled) {{
  throw new Error("Expected staticMode disabled-in-place run/mark and enabled doc drawer button");
}}
if (!domMap.get("view-overview").innerHTML.includes("platter")) throw new Error("IIFE boot did not render overview platter");
if (domMap.get("btn-lang").textContent !== "EN") throw new Error("Expected template-project default Chinese UI");
console.log("WEB_SCALE_OK");
"""
            (tmp_path / "verify_web.mjs").write_text(verify_js, encoding="utf-8")
            proc = subprocess.run(["node", "verify_web.mjs"], cwd=tmp_path, capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("WEB_SCALE_OK", proc.stdout)


if __name__ == "__main__":
    unittest.main()
