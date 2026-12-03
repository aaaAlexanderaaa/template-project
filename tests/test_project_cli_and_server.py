# Role: End-to-end tests for project.py CLI subcommands, init/sync workflows, HTTP perspective routes, and TOML write-backs.
# Out of scope: Static validator boundary permutations (covered by test_ssot_and_check_docs.py) and web UI checks (test_web_workbench.py).
# Anchors: spec=perspective.context-pack, spec=perspective.server, SRC-014, SRC-015

from __future__ import annotations

import json
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from projectlib.loader import load_project_graph  # noqa: E402
from projectlib.server import (  # noqa: E402
    archive_completed_milestone,
    create_perspective_server,
    export_standalone_html,
)


def _dispatch_http(
    httpd: object,
    method: str,
    path: str,
    payload: dict | None = None,
    headers: dict[str, str] | None = None,
    raw_body: bytes | None = None,
) -> tuple[int, str]:
    """Send a real HTTP/1.1 request over an in-process kernel socketpair (sandbox-safe)."""
    if raw_body is not None:
        body_bytes = raw_body
    elif payload is not None:
        body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    else:
        body_bytes = b""
    req_lines = [
        f"{method} {path} HTTP/1.1",
        "Host: 127.0.0.1",
        "Connection: close",
    ]
    for hk, hv in (headers or {}).items():
        req_lines.append(f"{hk}: {hv}")
    if raw_body is not None or payload is not None:
        req_lines.append("Content-Type: application/json; charset=utf-8")
        req_lines.append(f"Content-Length: {len(body_bytes)}")
    raw_req = ("\r\n".join(req_lines) + "\r\n\r\n").encode("utf-8") + body_bytes

    client_sock, server_sock = socket.socketpair()

    def _run_server() -> None:
        try:
            handler_cls = httpd.RequestHandlerClass  # type: ignore[attr-defined]
            handler_cls(server_sock, ("127.0.0.1", 0), httpd)
        finally:
            server_sock.close()

    try:
        worker = threading.Thread(target=_run_server, daemon=True)
        worker.start()
        client_sock.sendall(raw_req)
        client_sock.shutdown(socket.SHUT_WR)
        chunks: list[bytes] = []
        while True:
            data = client_sock.recv(65536)
            if not data:
                break
            chunks.append(data)
        worker.join(timeout=5)
    finally:
        client_sock.close()

    raw_resp = b"".join(chunks)
    head_bytes, _, resp_body = raw_resp.partition(b"\r\n\r\n")
    status_line = head_bytes.splitlines()[0].decode("latin1")
    status_code = int(status_line.split()[1])
    return status_code, resp_body.decode("utf-8")


class ProjectCliAndServerTests(unittest.TestCase):
    def test_project_init_cli_context_trace_and_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "project.py"), "--root", str(target), "init", "--name", "Demo Service", "--full", "--self-contained"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((target / "docs-policy.toml").is_file())
            self.assertTrue((target / "ARCHITECTURE.md").is_file())
            self.assertTrue((target / "AGENTS.md").is_file())
            self.assertTrue((target / "docs" / "README.md").is_file())
            self.assertTrue((target / "scripts" / "check_docs.py").is_file())

            chk_init = subprocess.run(
                [sys.executable, str(target / "scripts" / "check_docs.py"), "--strict"],
                cwd=target,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk_init.returncode, 0, chk_init.stdout + chk_init.stderr)

            # init must refuse to overwrite template-project itself
            guard_proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "project.py"), "--root", str(ROOT), "init", "--name", "Overwrite"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(guard_proc.returncode, 0)

            (target / "docs" / "specs").mkdir(parents=True, exist_ok=True)
            (target / "docs" / "specs" / "core.md").write_text(
                '---\nid: core.svc\ndomain: core\nowns: ["src/**"]\nsources: [SRC-001]\npromise: Fast response.\n---\n# Core Svc\n',
                encoding="utf-8",
            )
            (target / "src").mkdir(parents=True, exist_ok=True)
            (target / "src" / "main.py").write_text("# Role: Demo entrypoint.\ndef main():\n    return 1\n", encoding="utf-8")
            (target / "docs" / "work.toml").write_text(
                '[[milestones]]\nid = "M-DONE"\ndomain = "core"\nslot = "done"\nname = "Bootstrap"\n\n'
                '[[milestones]]\nid = "M-NOW"\ndomain = "core"\nslot = "now"\nname = "Active Slice"\n\n'
                '[[tasks]]\nid = "T-DONE"\nmilestone = "M-DONE"\ntitle = "Seed repo"\nstate = "done"\nhuman_check = "approved"\nspecs = ["core.svc"]\n\n'
                '[[tasks]]\nid = "T-NOW"\nmilestone = "M-NOW"\ntitle = "Build feature"\nstate = "active"\nhuman_check = "pending"\nspecs = ["core.svc"]\nsources = ["SRC-001"]\n',
                encoding="utf-8",
            )

            ctx_proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "project.py"), "--root", str(target), "context", "src/main.py", "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            capsule = json.loads(ctx_proc.stdout)
            self.assertTrue(capsule["found"])
            self.assertEqual(capsule["module"]["id"], "core.svc")
            self.assertEqual(capsule["module"]["promise"], "Fast response.")

            doc_ctx_proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "project.py"), "--root", str(target), "context", "AGENTS.md", "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            doc_ctx = json.loads(doc_ctx_proc.stdout)
            self.assertTrue(doc_ctx["found"])
            self.assertEqual(doc_ctx["focus_kind"], "document")

            task_txt_proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "project.py"), "--root", str(target), "context", "T-NOW"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("in progress", task_txt_proc.stdout)
            self.assertNotIn("Verbatim L1", task_txt_proc.stdout)

            trace_proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "project.py"), "--root", str(target), "trace", "SRC-001", "--json"],
                capture_output=True,
                text=True,
                check=True,
            )
            trace = json.loads(trace_proc.stdout)
            self.assertTrue(trace["found"])
            self.assertEqual(trace["modules"][0]["id"], "core.svc")

            # Archive M-DONE into docs/archive/work-m-done.toml
            arch_path = archive_completed_milestone(target, "M-DONE")
            self.assertTrue(arch_path.is_file())
            self.assertNotIn('id = "M-DONE"', (target / "docs" / "work.toml").read_text(encoding="utf-8"))
            self.assertIn('id = "M-DONE"', arch_path.read_text(encoding="utf-8"))

            reloaded = load_project_graph(target)
            self.assertTrue(reloaded.milestones["M-DONE"].archived)
            self.assertFalse(reloaded.milestones["M-NOW"].archived)

            with tempfile.TemporaryDirectory() as zh_tmp:
                zh_dir = Path(zh_tmp)
                zh_init = subprocess.run(
                    [sys.executable, str(SCRIPTS_DIR / "project.py"), "init", "--target", str(zh_dir), "--name", "中文服务", "--lang", "zh", "--full", "--self-contained"],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn("中文服务", zh_init.stdout)
                self.assertIn("原型验证期 (0->0.1)", zh_init.stdout)
                self.assertNotIn("stage=prototype", zh_init.stdout)
                self.assertIn("首个可用版本", (zh_dir / "docs" / "work.toml").read_text(encoding="utf-8"))
                self.assertIn("先用平实直接的中文", (zh_dir / "AGENTS.md").read_text(encoding="utf-8"))
                self.assertIn("系统架构总览", (zh_dir / "ARCHITECTURE.md").read_text(encoding="utf-8"))
                self.assertIn("平实", (zh_dir / "docs" / "README.md").read_text(encoding="utf-8"))
                self.assertIn("示例模块", (zh_dir / "docs" / "specs" / "example" / "module.md").read_text(encoding="utf-8"))
                zh_chk = subprocess.run(
                    [sys.executable, str(zh_dir / "scripts" / "check_docs.py"), "--strict"],
                    cwd=zh_dir,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(zh_chk.returncode, 0, zh_chk.stdout + zh_chk.stderr)

    def test_http_server_routes_and_toml_writebacks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "project.py"), "--root", str(root), "init", "--name", "Web Perspective Repo", "--full"],
                check=True,
                capture_output=True,
            )
            (root / "docs" / "specs").mkdir(parents=True, exist_ok=True)
            (root / "docs" / "specs" / "billing.md").write_text(
                '---\nid: billing.api\ndomain: core\nowns: ["src/**"]\nsources: [SRC-001]\npromise: Accurate billing.\n---\n# Billing API\n',
                encoding="utf-8",
            )
            (root / "src").mkdir(parents=True, exist_ok=True)
            (root / "src" / "billing.py").write_text("# Role: Billing API.\ndef charge():\n    return True\n", encoding="utf-8")
            (root / "docs" / "work.toml").write_text(
                '[[milestones]]\nid = "M-1"\ndomain = "core"\nslot = "now"\nname = "Billing Rollout"\n\n'
                '[[tasks]]\nid = "T-READY"\nmilestone = "M-1"\ntitle = "Invoice export"\nstate = "ready_for_check"\nhuman_check = "pending"\nspecs = ["billing.api"]\n\n'
                '[[tasks]]\nid = "T-BLOCKED"\nmilestone = "M-1"\ntitle = "Refund policy"\nstate = "blocked"\nhuman_check = "pending"\nspecs = ["billing.api"]\nsources = ["SRC-001"]\nblocker_question = "支持全额还是按比例退款？"\nblocker_options = ["A: 仅全额", "B: 支持按比例"]\n',
                encoding="utf-8",
            )
            for cmd in (
                ["git", "init"],
                ["git", "config", "user.email", "test@example.com"],
                ["git", "config", "user.name", "Test"],
                ["git", "add", "."],
                ["git", "commit", "-m", "initial"],
            ):
                subprocess.run(cmd, cwd=root, check=True, capture_output=True)

            httpd = create_perspective_server(root, host="127.0.0.1", port=0)
            try:
                st_html, html = _dispatch_http(httpd, "GET", "/")
                self.assertEqual(st_html, 200)
                self.assertIn("Project Overview", html)
                self.assertIn('name="project-csrf"', html)

                st_css, css = _dispatch_http(httpd, "GET", "/styles/tokens.css")
                self.assertEqual(st_css, 200)
                self.assertIn("--bg-canvas: #F5F5F7;", css)
                self.assertIn("--bg-platter: #FFFFFF;", css)

                st_404, _ = _dispatch_http(httpd, "GET", "/../docs-policy.toml")
                self.assertEqual(st_404, 404)

                st_g, body_g = _dispatch_http(httpd, "GET", "/api/graph")
                self.assertEqual(st_g, 200)
                graph_json = json.loads(body_g)
                token = graph_json["csrf_token"]
                self.assertEqual(graph_json["project"]["name"], "Web Perspective Repo")
                self.assertEqual(len(graph_json["blocked_inbox"]), 1)
                self.assertEqual(graph_json["blocked_inbox"][0]["task_id"], "T-BLOCKED")

                st_c, body_c = _dispatch_http(httpd, "GET", "/api/context?q=billing.api")
                self.assertEqual(st_c, 200)
                cap_json = json.loads(body_c)
                self.assertTrue(cap_json["found"])
                self.assertEqual(cap_json["module"]["promise"], "Accurate billing.")

                # Reject POST without X-Project-Token or from foreign Origin
                st_no_tok, _ = _dispatch_http(httpd, "POST", "/api/tasks/approve", {"task_id": "T-READY"})
                self.assertEqual(st_no_tok, 403)
                st_bad_orig, _ = _dispatch_http(
                    httpd,
                    "POST",
                    "/api/tasks/approve",
                    {"task_id": "T-READY"},
                    headers={"X-Project-Token": token, "Origin": "https://evil.example"},
                )
                self.assertEqual(st_bad_orig, 403)

                auth_headers = {"X-Project-Token": token}
                # Malformed JSON -> 400; missing task_id -> 404
                st_bad_json, _ = _dispatch_http(
                    httpd, "POST", "/api/tasks/approve", headers=auth_headers, raw_body=b"{invalid"
                )
                self.assertEqual(st_bad_json, 400)
                st_missing, _ = _dispatch_http(
                    httpd, "POST", "/api/tasks/approve", {"task_id": "T-MISSING"}, headers=auth_headers
                )
                self.assertEqual(st_missing, 404)

                # Approve T-READY (transitions ready_for_check -> done + approved)
                st_app, body_app = _dispatch_http(httpd, "POST", "/api/tasks/approve", {"task_id": "T-READY"}, headers=auth_headers)
                self.assertEqual(st_app, 200)
                self.assertTrue(json.loads(body_app)["ok"])

                # Resolve T-BLOCKED with multiline/quoted human decision (tests TOML escaping)
                resolution_text = "首期只做\"全额退款\"\n并保留'''原单凭证'''。"
                st_blk, body_blk = _dispatch_http(
                    httpd,
                    "POST",
                    "/api/tasks/resolve-blocker",
                    {"task_id": "T-BLOCKED", "resolution": resolution_text},
                    headers=auth_headers,
                )
                self.assertEqual(st_blk, 200)
                self.assertTrue(json.loads(body_blk)["ok"])

                # Mark review anchor & verify /api/diff + /api/tests/run schemas
                st_rev, body_rev = _dispatch_http(httpd, "POST", "/api/review/mark", {}, headers=auth_headers)
                self.assertEqual(st_rev, 200)
                self.assertTrue(json.loads(body_rev)["ok"])

                (root / "README.md").write_text("# Role: Root README.\nUpdated.\n", encoding="utf-8")
                st_diff, body_diff = _dispatch_http(httpd, "GET", "/api/diff")
                self.assertEqual(st_diff, 200)
                diff_json = json.loads(body_diff)
                self.assertTrue(diff_json["domains"], diff_json)
                for dg in diff_json["domains"]:
                    self.assertIsInstance(dg["files"], int)
                    self.assertIsInstance(dg["changed_files"], list)

                st_tests, body_tests = _dispatch_http(httpd, "POST", "/api/tests/run", {}, headers=auth_headers)
                self.assertEqual(st_tests, 200)
                tests_json = json.loads(body_tests)
                self.assertIn("ok", tests_json)
                self.assertIn("exit_code", tests_json.get("result", {}))

                updated = load_project_graph(root)
                self.assertEqual(updated.tasks["T-READY"].human_check, "approved")
                self.assertEqual(updated.tasks["T-READY"].state, "done")
                self.assertEqual(updated.tasks["T-BLOCKED"].state, "active")
                self.assertEqual(updated.tasks["T-BLOCKED"].blocker_question, "")
                self.assertIn("SRC-002", updated.sources)
                self.assertEqual(updated.sources["SRC-002"].quote, resolution_text)

                out_html = export_standalone_html(root, root / "snapshot.html")
                snap_txt = out_html.read_text(encoding="utf-8")
                self.assertIn("window.__PERSPECTIVE_DATA__", snap_txt)
                self.assertNotIn('src="/js/app.js"', snap_txt)
                self.assertNotIn("cdn.jsdelivr.net", snap_txt)
                self.assertNotIn("style=\"", snap_txt)
            finally:
                httpd.server_close()

    def test_init_nonstandard_dirs_copied_checkout_and_sync(self) -> None:
        # 1. Mixed non-standard dir (backend/*.vue) + user scripts/deploy.py + root manage.py
        with tempfile.TemporaryDirectory() as tmp1:
            repo1 = Path(tmp1)
            (repo1 / "backend").mkdir()
            (repo1 / "backend" / "app.vue").write_text("<!-- Role: Vue app root. -->\n<template><div /></template>\n", encoding="utf-8")
            (repo1 / "scripts").mkdir()
            (repo1 / "scripts" / "deploy.py").write_text("# Role: Deploy helper.\ndef deploy(): return 0\n", encoding="utf-8")
            (repo1 / "manage.py").write_text("# Role: Management runner.\ndef run(): return 0\n", encoding="utf-8")
            res1 = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "project.py"), "init", "--target", str(repo1), "--name", "后端服务", "--lang", "zh", "--stage", "usable", "--full", "--self-contained"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res1.returncode, 0, res1.stdout + res1.stderr)
            pol1 = (repo1 / "docs-policy.toml").read_text(encoding="utf-8")
            self.assertIn('stage = "observed"', pol1)
            for root_name in ("backend", "scripts", "manage.py"):
                self.assertIn(root_name, pol1)
            self.assertEqual(subprocess.run([sys.executable, "-B", str(repo1 / "scripts" / "check_docs.py")], cwd=repo1, capture_output=True).returncode, 0)
            strict1 = subprocess.run([sys.executable, "-B", str(repo1 / "scripts" / "check_docs.py"), "--strict"], cwd=repo1, capture_output=True, text=True)
            self.assertNotEqual(strict1.returncode, 0)
            self.assertIn("unclaimed_source", strict1.stdout)
            st1 = subprocess.run([sys.executable, "-B", str(repo1 / "scripts" / "project.py"), "status", "--json"], cwd=repo1, capture_output=True, text=True, check=True)
            st1_data = json.loads(st1.stdout)
            self.assertNotIn("capsules", st1_data)
            file_paths = {f["path"] for cap in st1_data.get("context_packs", {}).values() for f in cap.get("telemetry", {}).get("files", [])}
            self.assertIn("backend/app.vue", file_paths)
            self.assertIn("scripts/deploy.py", file_paths)
            self.assertIn("manage.py", file_paths)
            self.assertFalse(any("scripts/projectlib/" in p for p in file_paths), file_paths)

        # 2. Full copied template checkout (with template docs, domains, ADRs, examples, non-template remote)
        with tempfile.TemporaryDirectory() as tmp2:
            repo2 = Path(tmp2)
            for fname in ("AGENTS.md", "ARCHITECTURE.md", "README.md", "README_CN.md", "docs-policy.toml", "architecture-rules.toml"):
                shutil.copy2(ROOT / fname, repo2 / fname)
            shutil.copytree(ROOT / "docs", repo2 / "docs")
            shutil.copytree(ROOT / "examples", repo2 / "examples")
            shutil.copytree(ROOT / "tests", repo2 / "tests")
            for cmd in (["git", "init"], ["git", "config", "user.email", "t@e.com"], ["git", "config", "user.name", "T"], ["git", "remote", "add", "origin", "https://example.com/forked-app.git"], ["git", "add", "."], ["git", "commit", "-m", "fork"]):
                subprocess.run(cmd, cwd=repo2, check=True, capture_output=True)
            head2 = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo2, check=True, capture_output=True, text=True).stdout.strip()
            res2 = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "project.py"), "init", "--target", str(repo2), "--name", "Forked App", "--lang", "en"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res2.returncode, 0, res2.stdout + res2.stderr)
            pol2 = (repo2 / "docs-policy.toml").read_text(encoding="utf-8")
            self.assertIn('identity = "product"', pol2)
            self.assertNotIn('identity = "template"', pol2)
            self.assertFalse((repo2 / "docs" / "specs" / "discipline").exists())
            self.assertFalse((repo2 / "examples" / "reference-app").exists())
            self.assertFalse((repo2 / "README_CN.md").exists())
            self.assertNotIn("SRC-022", (repo2 / "docs" / "sources.toml").read_text(encoding="utf-8"))
            self.assertIn(f'review_anchor_sha = "{head2}"', pol2)
            strict2 = subprocess.run([sys.executable, "-B", str(repo2 / "scripts" / "check_docs.py"), "--strict"], cwd=repo2, capture_output=True, text=True)
            self.assertEqual(strict2.returncode, 0, strict2.stdout + strict2.stderr)
            self.assertIn("check_docs: OK", strict2.stdout)
            status2 = subprocess.run([sys.executable, "-B", str(repo2 / "scripts" / "project.py"), "status"], cwd=repo2, capture_output=True, text=True)
            self.assertEqual(status2.returncode, 0, status2.stdout + status2.stderr)
            self.assertIn("+0 commits", status2.stdout)

            # 3. --sync preserves review_anchor_sha, inserts missing harness_paths/discipline_version, skips example starter, prints Synced + docs/README & legacy severity notices
            old_pol = re.sub(r'^\s*(?:discipline_version|review_anchor_sha)\s*=.*\r?\n?', "", pol2, flags=re.MULTILINE)
            old_pol = re.sub(r'harness_paths\s*=\s*\[.*?\]\r?\n?', "", old_pol, flags=re.S)
            old_pol = old_pol.replace("[collaboration]\n", '[collaboration]\nreview_anchor_sha = "abc1234"\n', 1)
            old_pol = old_pol.replace('disclaimer_phrases = "advisory"', 'startup_disclaimers = "error"') + "\n# custom_marker\n"
            (repo2 / "docs-policy.toml").write_text(old_pol, encoding="utf-8")
            res_sync = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "project.py"), "init", "--target", str(repo2), "--sync"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(res_sync.returncode, 0, res_sync.stdout + res_sync.stderr)
            self.assertIn("Synced", res_sync.stdout)
            self.assertIn("AGENTS.md", res_sync.stdout)
            self.assertIn("docs-readme.md", res_sync.stdout)
            self.assertIn("startup_disclaimers", res_sync.stdout)
            import tomllib
            expected_ver = tomllib.loads((ROOT / "docs-policy.toml").read_text(encoding="utf-8"))["discipline_version"]
            synced_pol = (repo2 / "docs-policy.toml").read_text(encoding="utf-8")
            self.assertIn(f'discipline_version = "{expected_ver}"', synced_pol)
            self.assertIn('review_anchor_sha = "abc1234"', synced_pol)
            self.assertIn('"scripts/projectlib"', synced_pol)
            self.assertIn("# custom_marker", synced_pol)
            self.assertEqual(subprocess.run([sys.executable, "-B", str(repo2 / "scripts" / "check_docs.py"), "--strict"], cwd=repo2, capture_output=True).returncode, 0)

            for hp_snippet in ("harness_paths = ['tests', 'tmp']\n", 'harness_paths = [\n  "tests"\n  # keep\n]\n'):
                variant = re.sub(r"\[layout\].*?(?=\n\[|\Z)", f"[layout] # paths\nsource_roots = [\"src\"]\n{hp_snippet}", pol2, count=1, flags=re.S)
                variant = variant.replace("[collaboration]\n", "[collaboration] # team\n", 1)
                (repo2 / "docs-policy.toml").write_text(variant, encoding="utf-8")
                v_sync = subprocess.run([sys.executable, str(SCRIPTS_DIR / "project.py"), "init", "--target", str(repo2), "--sync"], capture_output=True, text=True, check=False)
                self.assertEqual(v_sync.returncode, 0, v_sync.stdout + v_sync.stderr)
                parsed_v = tomllib.loads((repo2 / "docs-policy.toml").read_text(encoding="utf-8"))
                self.assertIn("scripts/projectlib", parsed_v["layout"]["harness_paths"])
                self.assertEqual(subprocess.run([sys.executable, "-B", str(repo2 / "scripts" / "check_docs.py"), "--strict"], cwd=repo2, capture_output=True).returncode, 0)

        # 4. In-place init on remote-less ZIP copy & cloned repo with --lang zh (+ --sync without docs/specs or code files)
        with tempfile.TemporaryDirectory() as tmp3:
            zip_repo = Path(tmp3)
            for fname in ("AGENTS.md", "ARCHITECTURE.md", "README.md", "README_CN.md", "docs-policy.toml", "architecture-rules.toml"):
                shutil.copy2(ROOT / fname, zip_repo / fname)
            for sub in ("docs", "examples", "scripts", "templates", "tests", ".agents"):
                shutil.copytree(ROOT / sub, zip_repo / sub, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            res_zip = subprocess.run([sys.executable, "-B", "scripts/project.py", "init", "--name", "ZipApp", "--lang", "zh"], cwd=zip_repo, capture_output=True, text=True, check=False)
            self.assertEqual(res_zip.returncode, 0, res_zip.stdout + res_zip.stderr)
            self.assertIn("决策", (zip_repo / "templates" / "adr.md").read_text(encoding="utf-8"))
            self.assertEqual(subprocess.run([sys.executable, "-B", "scripts/check_docs.py", "--strict"], cwd=zip_repo, capture_output=True).returncode, 0)

        with tempfile.TemporaryDirectory() as tmp4:
            nospec = Path(tmp4)
            (nospec / "docs").mkdir()
            (nospec / "AGENTS.md").write_text("# LegacyRepo\nPlain repo guide.\n", encoding="utf-8")
            (nospec / "ARCHITECTURE.md").write_text("# LegacyRepo\nSystem overview.\n", encoding="utf-8")
            (nospec / "docs" / "sources.toml").write_text('[[sources]]\nid = "SRC-001"\ndate = "2026-11-15"\nstatus = "active"\ncontext = "Goal"\nquote = "Initial goal"\n', encoding="utf-8")
            (nospec / "docs" / "work.toml").write_text('[[milestones]]\nid = "M-01"\ndomain = "core"\nname = "M1"\nslot = "now"\n', encoding="utf-8")
            (nospec / "docs-policy.toml").write_text('version = 2\n[project]\nidentity = "product"\ndefault_stage = "usable"\nlanguage = "en"\n[layout]\nsource_roots = ["src"]\n', encoding="utf-8")
            sync_empty = subprocess.run([sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(nospec), "--sync"], capture_output=True, text=True, check=False)
            self.assertEqual(sync_empty.returncode, 0, sync_empty.stdout + sync_empty.stderr)
            self.assertIn("usable", sync_empty.stdout)
            self.assertNotIn("New Project", sync_empty.stdout)
            self.assertNotIn("preserved existing docs/README.md", sync_empty.stdout)
            self.assertFalse((nospec / "docs" / "README.md").exists())
            self.assertFalse((nospec / "docs" / "specs" / "example").exists())
            self.assertFalse((nospec / "src" / "example").exists())
            self.assertFalse((nospec / "tests" / "test_smoke.py").exists())
            self.assertFalse((nospec / "scripts" / "projectlib").exists())

    def test_minimal_default_init_growth_pruning_and_external_tools(self) -> None:
        # 1. Default init (EN & ZH): minimal files only, zero vendored scripts/contracts/skills, external --root checks pass
        for lang, name in (("en", "Tiny Tool"), ("zh", "小工具")):
            with tempfile.TemporaryDirectory() as tmp:
                repo = Path(tmp)
                res = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(repo), "--name", name, "--lang", lang],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
                self.assertTrue((repo / "AGENTS.md").is_file())
                self.assertTrue((repo / "docs-policy.toml").is_file())
                self.assertTrue((repo / "README.md").is_file())
                for absent in ("scripts", "docs", "templates", ".agents", "ARCHITECTURE.md", "architecture-rules.toml", "src", "tests"):
                    self.assertFalse((repo / absent).exists(), f"Default minimal init must not create {absent}")
                policy_txt = (repo / "docs-policy.toml").read_text(encoding="utf-8")
                self.assertNotIn("[adoption]", policy_txt)
                self.assertIn(f'language = "{lang}"', policy_txt)

                # Root single-file script is auto-detected by external --root status/check (with --root before or after subcommand)
                (repo / "tool.py").write_text("def run():\n    return 1\n", encoding="utf-8")
                chk = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS_DIR / "check_docs.py"), "--root", str(repo), "--strict"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
                for st_args in (
                    ("--root", str(repo), "status", "--json"),
                    ("status", "--root", str(repo), "--json"),
                ):
                    st = subprocess.run(
                        [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), *st_args],
                        capture_output=True,
                        text=True,
                        check=True,
                    )
                    st_data = json.loads(st.stdout)
                    self.assertEqual(st_data["project"]["name"], name)
                    self.assertGreaterEqual(st_data["project"]["total_loc"], 2)

                # 2. Grow cleanly into --full WITHOUT re-passing --name/--lang/--stage: preserves existing metadata & upgrades unmodified AGENTS.md
                grow = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(repo), "--full"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(grow.returncode, 0, grow.stdout + grow.stderr)
                self.assertTrue((repo / "ARCHITECTURE.md").is_file())
                self.assertTrue((repo / "docs" / "sources.toml").is_file())
                self.assertFalse((repo / "scripts").exists())
                arch_full = (repo / "ARCHITECTURE.md").read_text(encoding="utf-8")
                self.assertIn(name, arch_full)
                pol_full = (repo / "docs-policy.toml").read_text(encoding="utf-8")
                self.assertIn(f'language = "{lang}"', pol_full)
                agents_full = (repo / "AGENTS.md").read_text(encoding="utf-8")
                self.assertIn("docs/sources.toml", agents_full)
                if lang == "zh":
                    self.assertIn("系统架构总览", arch_full)
                    self.assertIn("平实直接的中文", agents_full)
                chk_grown = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS_DIR / "check_docs.py"), "--root", str(repo)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(chk_grown.returncode, 0, chk_grown.stdout + chk_grown.stderr)

                # Add a module spec -> ownership & Role header enforcement activates automatically
                (repo / "docs" / "specs" / "core").mkdir(parents=True, exist_ok=True)
                (repo / "docs" / "specs" / "core" / "tool.md").write_text(
                    '---\nid: core.tool\ndomain: core\nstage: usable\nowns: ["tool.py"]\npromise: Runs cleanly.\n---\n# 核心工具\n\n运行说明。\n',
                    encoding="utf-8",
                )
                (repo / "docs-policy.toml").write_text(
                    (repo / "docs-policy.toml").read_text(encoding="utf-8").replace('stage = "observed"', 'stage = "adopted"'),
                    encoding="utf-8",
                )
                chk_missing_role = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS_DIR / "check_docs.py"), "--root", str(repo)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(chk_missing_role.returncode, 0)
                self.assertIn("missing_role_header", chk_missing_role.stdout)

                # Ready-for-sign-off tasks show up in terminal `project.py status`
                (repo / "docs" / "work.toml").write_text(
                    (repo / "docs" / "work.toml").read_text(encoding="utf-8").replace('state = "active"', 'state = "ready_for_check"'),
                    encoding="utf-8",
                )
                st_text = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "status", "--root", str(repo)],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn("T-01", st_text.stdout)
                self.assertTrue("READY FOR OWNER SIGN-OFF" in st_text.stdout or "等待负责人验收" in st_text.stdout, st_text.stdout)

                # 3. Simplify back: remove docs/specs and [adoption] -> external --root check passes again cleanly
                shutil.rmtree(repo / "docs" / "specs")
                simplified_pol = re.sub(r"(?ms)^\[adoption\].*?(?=^\[|\Z)", "", (repo / "docs-policy.toml").read_text(encoding="utf-8"))
                (repo / "docs-policy.toml").write_text(simplified_pol, encoding="utf-8")
                chk_back = subprocess.run(
                    [sys.executable, "-B", str(SCRIPTS_DIR / "check_docs.py"), "--root", str(repo)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(chk_back.returncode, 0, chk_back.stdout + chk_back.stderr)

        # 4. Un-vendoring a self-contained repo + --sync does not re-inject scripts; non-UI repo skips frontend assets and web UI by default; --skills opt-in & --sync refresh works
        with tempfile.TemporaryDirectory() as tmp2:
            cli_repo = Path(tmp2)
            (cli_repo / "app").mkdir()
            (cli_repo / "app" / "main.py").write_text("# Role: CLI entrypoint.\nprint(1)\n", encoding="utf-8")
            sc = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(cli_repo), "--name", "Headless CLI", "--full", "--self-contained"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sc.returncode, 0, sc.stdout + sc.stderr)
            self.assertTrue((cli_repo / "scripts" / "projectlib").is_dir())
            self.assertFalse((cli_repo / "scripts" / "projectlib" / "web").exists())
            self.assertTrue((cli_repo / ".agents" / "skills" / "grill" / "SKILL.md").is_file())
            self.assertFalse((cli_repo / ".agents" / "skills" / "frontend-design-engineering" / "SKILL.md").exists())
            self.assertFalse((cli_repo / "templates" / "design-system.md").exists())
            self.assertFalse((cli_repo / "templates" / "surface-spec.md").exists())

            # Remove vendored scripts/contracts to switch back to external --root tooling; --sync respects the pruning and stays clean under check_docs
            shutil.rmtree(cli_repo / "scripts")
            shutil.rmtree(cli_repo / "docs" / "contracts")
            (cli_repo / "docs-policy.toml").write_text(
                re.sub(r'discipline_version\s*=\s*"[^"]+"', 'discipline_version = "2026.11.1"', (cli_repo / "docs-policy.toml").read_text(encoding="utf-8")),
                encoding="utf-8",
            )
            res_sync = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(cli_repo), "--sync"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_sync.returncode, 0, res_sync.stdout + res_sync.stderr)
            self.assertIn("external --root tools", res_sync.stdout)
            self.assertIn("release-notes.md", res_sync.stdout)
            self.assertFalse((cli_repo / "scripts").exists())
            self.assertFalse((cli_repo / "docs" / "contracts").exists())
            chk_pruned = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "check_docs.py"), "--root", str(cli_repo)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk_pruned.returncode, 0, chk_pruned.stdout + chk_pruned.stderr)

        with tempfile.TemporaryDirectory() as tmp3:
            opt_repo = Path(tmp3)
            res_sk = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(opt_repo), "--name", "Skill Pick", "--skills", "grill,deep-research"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res_sk.returncode, 0, res_sk.stdout + res_sk.stderr)
            self.assertTrue((opt_repo / ".agents" / "skills" / "grill" / "SKILL.md").is_file())
            self.assertTrue((opt_repo / ".agents" / "skills" / "deep-research" / "SKILL.md").is_file())
            self.assertFalse((opt_repo / ".agents" / "skills" / "frontend-design-engineering").exists())
            self.assertFalse((opt_repo / "scripts").exists())
            # Customize AGENTS.md -> growing with --full preserves it and prints merge hint
            (opt_repo / "AGENTS.md").write_text("# Custom Minimal Rules\nKeep my local rule.\n", encoding="utf-8")
            grow_custom = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(opt_repo), "--full"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(grow_custom.returncode, 0, grow_custom.stdout + grow_custom.stderr)
            self.assertIn("Keep my local rule.", (opt_repo / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertIn("preserved existing AGENTS.md", grow_custom.stdout)
            # --sync refreshes already-installed skills without copying scripts or adding unselected skills
            (opt_repo / ".agents" / "skills" / "grill" / "SKILL.md").write_text("# Stale grill skill\n", encoding="utf-8")
            sync_sk = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(opt_repo), "--sync"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sync_sk.returncode, 0, sync_sk.stdout + sync_sk.stderr)
            self.assertNotIn("Stale grill skill", (opt_repo / ".agents" / "skills" / "grill" / "SKILL.md").read_text(encoding="utf-8"))
            self.assertFalse((opt_repo / "scripts").exists())
            self.assertFalse((opt_repo / ".agents" / "skills" / "frontend-design-engineering").exists())

        # 5. --sync protects product-owned templates/ and docs/guides/, never creates missing docs/sources/work/README,
        # never re-injects deleted files or opted-out skills in headless --self-contained repos, and growth preserves custom policy + name + review_anchor_sha.
        with tempfile.TemporaryDirectory() as tmp4:
            web_app = Path(tmp4)
            subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(web_app), "--name", "Flask App"],
                check=True,
                capture_output=True,
            )
            (web_app / "templates").mkdir()
            (web_app / "templates" / "index.html").write_text("<h1>Hello</h1>\n", encoding="utf-8")
            (web_app / "docs" / "guides").mkdir(parents=True)
            (web_app / "docs" / "guides" / "README.md").write_text("# My Product Guides\n", encoding="utf-8")
            (web_app / "docs" / "guides" / "deploy.md").write_text("# Deploy Guide\n", encoding="utf-8")
            (web_app / "ARCHITECTURE.md").write_text("---\nid: system.root\nname: Flask App\nstage: prototype\n---\n# Architecture\n", encoding="utf-8")
            sync_web = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(web_app), "--sync"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sync_web.returncode, 0, sync_web.stdout + sync_web.stderr)
            self.assertFalse((web_app / "templates" / "adr.md").exists(), "Product templates/ must not receive governance templates on --sync")
            self.assertEqual((web_app / "docs" / "guides" / "README.md").read_text(encoding="utf-8"), "# My Product Guides\n")
            self.assertFalse((web_app / "docs" / "guides" / "grill.md").exists())
            self.assertFalse((web_app / "docs" / "README.md").exists(), "--sync must never create missing docs/README.md")
            self.assertFalse((web_app / "docs" / "sources.toml").exists(), "--sync must never create missing docs/sources.toml")
            self.assertFalse((web_app / "docs" / "work.toml").exists(), "--sync must never create missing docs/work.toml")
            chk_web = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "check_docs.py"), "--root", str(web_app), "--strict"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk_web.returncode, 0, chk_web.stdout + chk_web.stderr)

        with tempfile.TemporaryDirectory() as tmp5:
            ci_repo = Path(tmp5)
            subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(ci_repo), "--name", "CI Core", "--full", "--self-contained", "--skills", "none"],
                check=True,
                capture_output=True,
            )
            # 1. Simulate upgrading a 2026.11.9 self-contained repo (has docs/guides/README.md + onboarding.md, missing new release-notes.md):
            # --sync must deliver release-notes.md so check_docs --strict stays clean with zero broken links.
            (ci_repo / "docs" / "guides" / "release-notes.md").unlink()
            # 2. Prune docs/contracts/README.md + one contract and one template while keeping scripts/ for CI;
            # --sync must NOT re-inject deleted standalone contracts, templates, or core skills.
            (ci_repo / "docs" / "contracts" / "README.md").unlink()
            (ci_repo / "docs" / "contracts" / "frontend-and-visual-discipline.md").unlink()
            (ci_repo / "templates" / "charter.md").unlink()
            sync_ci = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(ci_repo), "--sync"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sync_ci.returncode, 0, sync_ci.stdout + sync_ci.stderr)
            self.assertTrue((ci_repo / "docs" / "guides" / "release-notes.md").is_file())
            self.assertFalse((ci_repo / "docs" / "contracts" / "frontend-and-visual-discipline.md").exists())
            self.assertFalse((ci_repo / "templates" / "charter.md").exists())
            self.assertFalse((ci_repo / ".agents" / "skills").exists())
            chk_ci = subprocess.run(
                [sys.executable, "-B", str(ci_repo / "scripts" / "check_docs.py"), "--strict"],
                cwd=ci_repo,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk_ci.returncode, 0, chk_ci.stdout + chk_ci.stderr)

            # Adding --self-contained to an already --full repo without --name preserves project name (including fallback from ARCHITECTURE.md)
            pol_no_name = re.sub(r'^\s*name\s*=.*\r?\n?', "", (ci_repo / "docs-policy.toml").read_text(encoding="utf-8"), flags=re.MULTILINE)
            (ci_repo / "docs-policy.toml").write_text(pol_no_name, encoding="utf-8")
            add_sc = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(ci_repo), "--self-contained"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(add_sc.returncode, 0, add_sc.stdout + add_sc.stderr)
            self.assertIn("name=CI Core", add_sc.stdout)
            self.assertNotIn("New Project", add_sc.stdout)

        with tempfile.TemporaryDirectory() as tmp6:
            cust_repo = Path(tmp6)
            subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(cust_repo), "--name", "Custom Policy", "--lang", "en"],
                check=True,
                capture_output=True,
            )
            # Add custom budgets, commands, doc_roots, and review_anchor_sha before growing to --full
            pol_p = cust_repo / "docs-policy.toml"
            pol_p.write_text(
                pol_p.read_text(encoding="utf-8")
                + '\n[collaboration]\nmode = "unattended"\nreview_anchor_sha = "deadbeef"\n\n[layout]\nsource_roots = ["src"]\ndoc_roots = ["notes"]\n\n[budgets]\nmax_source_lines = 400\n\n[commands]\ntest = "pytest"\n',
                encoding="utf-8",
            )
            grow_cust = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(cust_repo), "--full"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(grow_cust.returncode, 0, grow_cust.stdout + grow_cust.stderr)
            import tomllib
            grown_cfg = tomllib.loads(pol_p.read_text(encoding="utf-8"))
            self.assertEqual(grown_cfg["project"]["name"], "Custom Policy")
            self.assertEqual(grown_cfg["collaboration"]["mode"], "unattended")
            self.assertEqual(grown_cfg["collaboration"]["review_anchor_sha"], "deadbeef")
            self.assertEqual(grown_cfg["layout"]["doc_roots"], ["notes"])
            self.assertEqual(grown_cfg["budgets"]["max_source_lines"], 400)
            self.assertEqual(grown_cfg["commands"]["test"], "pytest")
            self.assertIn("adoption", grown_cfg)
            self.assertIn("severity", grown_cfg)
            # Incremental --skills call without --sync must NOT clobber review_anchor_sha
            add_sk = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(cust_repo), "--skills", "grill"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(add_sk.returncode, 0, add_sk.stdout + add_sk.stderr)
            self.assertEqual(tomllib.loads(pol_p.read_text(encoding="utf-8"))["collaboration"]["review_anchor_sha"], "deadbeef")
            # --sync must never alter [adoption].stage even if code exists without docs/specs
            (cust_repo / "src").mkdir(exist_ok=True)
            (cust_repo / "src" / "a.py").write_text("# Role: A.\n", encoding="utf-8")
            shutil.rmtree(cust_repo / "docs" / "specs")
            pol_p.write_text(pol_p.read_text(encoding="utf-8").replace('stage = "observed"', 'stage = "adopted"'), encoding="utf-8")
            sync_stage = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(cust_repo), "--sync"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sync_stage.returncode, 0, sync_stage.stdout + sync_stage.stderr)
            self.assertEqual(tomllib.loads(pol_p.read_text(encoding="utf-8"))["adoption"]["stage"], "adopted")

        # 6. Minimal -> --full on a repo with NO git commits must strip template-project's review_anchor_sha;
        # incremental --skills on an unnamed repo must not stamp name = "New Project".
        with tempfile.TemporaryDirectory() as tmp7:
            nogit = Path(tmp7)
            subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(nogit), "--name", "NoGit App"],
                check=True,
                capture_output=True,
            )
            subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(nogit), "--full"],
                check=True,
                capture_output=True,
            )
            nogit_pol = (nogit / "docs-policy.toml").read_text(encoding="utf-8")
            self.assertNotIn("review_anchor_sha", nogit_pol, "Template review_anchor_sha leaked into git-less repo")

            # Remove name from policy and ARCHITECTURE.md frontmatter -> incremental --skills must not stamp "New Project"
            (nogit / "docs-policy.toml").write_text(
                re.sub(r'^\s*name\s*=.*\r?\n?', "", nogit_pol, flags=re.MULTILINE),
                encoding="utf-8",
            )
            (nogit / "ARCHITECTURE.md").write_text("# Unnamed Repo\nPlain overview.\n", encoding="utf-8")
            subprocess.run(
                [sys.executable, "-B", str(SCRIPTS_DIR / "project.py"), "init", "--target", str(nogit), "--skills", "grill"],
                check=True,
                capture_output=True,
            )
            self.assertNotIn("New Project", (nogit / "docs-policy.toml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
