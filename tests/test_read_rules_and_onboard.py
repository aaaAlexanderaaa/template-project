# Role: Tests topic rule loading (`read_rules.py`), template fallback for external `--root` repos, and external repository onboarding (`onboard`).
# Out of scope: HTTP server and static AST import scanning.
# Anchors: spec=graph.validator, ADR-002, ADR-014, SRC-010, SRC-013, SRC-049

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
READ_RULES = ROOT / "scripts" / "read_rules.py"


class ReadRulesAndOnboardTests(unittest.TestCase):
    def _run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(READ_RULES), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_list_prepare_fallback_and_root_flag_positions(self) -> None:
        listed = self._run_cli("list")
        self.assertEqual(listed.returncode, 0, listed.stderr)
        catalog = json.loads(listed.stdout)
        self.assertIn("architecture", catalog["concerns"])
        self.assertIn("css", catalog["concerns"])
        self.assertIn("verification", catalog["concerns"])

        prepared = self._run_cli("prepare", "--concern", "architecture", "--concern", "css", "--owner", "state=ARCHITECTURE.md")
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        json_head = prepared.stdout.split("\n=== UNIT ", 1)[0]
        manifest = json.loads(json_head)
        units = {u["identity"] for u in manifest["units"]}
        self.assertIn("AGENTS.md", units)
        self.assertIn("ARCHITECTURE.md", units)
        self.assertIn("docs/README.md#language-standard", units)
        self.assertIn("docs/contracts/architecture-and-modularity.md#css-modularity", units)
        self.assertTrue(all("sha256" not in u for u in manifest["units"]))
        self.assertIn("tokens.css", prepared.stdout)

        # Verification concern includes stage rigor, environment-aware review, and data/metric provenance
        prep_ver = self._run_cli("prepare", "--concern", "verification")
        self.assertEqual(prep_ver.returncode, 0, prep_ver.stderr)
        ver_manifest = json.loads(prep_ver.stdout.split("\n=== UNIT ", 1)[0])
        ver_units = {u["identity"] for u in ver_manifest["units"]}
        for expected_u in (
            "docs/contracts/delivery-and-verification.md#stage-rigor",
            "docs/contracts/delivery-and-verification.md#environment-aware-review",
            "docs/contracts/delivery-and-verification.md#data-metric-provenance",
        ):
            self.assertIn(expected_u, ver_units)

        # Removed SHA-256 `read` subcommand fails loudly
        removed_read = self._run_cli("read", "--unit", "AGENTS.md")
        self.assertNotEqual(removed_read.returncode, 0)

        # External minimal repo (no local docs/contracts) resolves local AGENTS.md and falls back to template contracts,
        # without bleeding template-project headings into the target repo's own AGENTS.md / ARCHITECTURE.md namespace,
        # and `--root` works both before and after the subcommand.
        with tempfile.TemporaryDirectory() as ext_dir:
            ext = Path(ext_dir)
            (ext / "AGENTS.md").write_text("# Custom Minimal Agent Rules\nLocal minimal rule marker.\n", encoding="utf-8")
            (ext / "ARCHITECTURE.md").write_text("# Custom Product Arch\nLocal architecture marker.\n", encoding="utf-8")
            ext_list = json.loads(self._run_cli("--root", ext_dir, "list").stdout)
            self.assertNotIn("AGENTS.md#6-copied-checkout-guard", ext_list["units"])
            self.assertNotIn("ARCHITECTURE.md#4-subsystems-ordered-by-product-role", ext_list["units"])
            for args in (
                ("--root", ext_dir, "prepare", "--concern", "frontend"),
                ("prepare", "--concern", "frontend", "--root", ext_dir),
            ):
                ext_prep = self._run_cli(*args)
                self.assertEqual(ext_prep.returncode, 0, ext_prep.stderr)
                ext_manifest = json.loads(ext_prep.stdout.split("\n=== UNIT ", 1)[0])
                ext_units = {u["identity"] for u in ext_manifest["units"]}
                self.assertIn("AGENTS.md", ext_units)
                self.assertIn("docs/contracts/frontend-and-visual-discipline.md#frontend-engineering-baseline", ext_units)
                self.assertIn("Local minimal rule marker.", ext_prep.stdout)

        # Standalone minimal --self-contained repo (without --full / docs/README.md) runs local read_rules.py prepare cleanly on every concern
        with tempfile.TemporaryDirectory() as sc_dir:
            init_sc = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts" / "project.py"), "init", "--target", sc_dir, "--name", "Minimal CI", "--self-contained"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(init_sc.returncode, 0, init_sc.stdout + init_sc.stderr)
            self.assertFalse((Path(sc_dir) / "docs" / "README.md").exists())
            for concern in ("general", "language", "architecture", "verification"):
                sc_prep = subprocess.run(
                    [sys.executable, "-B", "scripts/read_rules.py", "prepare", "--concern", concern],
                    cwd=sc_dir,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(sc_prep.returncode, 0, f"concern={concern} failed:\n{sc_prep.stdout}\n{sc_prep.stderr}")
                self.assertIn("=== UNIT AGENTS.md ===", sc_prep.stdout)
            # Even with a custom docs/README.md lacking required-reading markers, local prepare still succeeds cleanly
            (Path(sc_dir) / "docs" / "README.md").write_text("# Custom Product Docs Index\nNo markers here.\n", encoding="utf-8")
            sc_custom = subprocess.run(
                [sys.executable, "-B", "scripts/read_rules.py", "prepare", "--concern", "general"],
                cwd=sc_dir,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sc_custom.returncode, 0, sc_custom.stdout + sc_custom.stderr)

    def test_onboard_empty_unadopted_and_adopted_targets(self) -> None:
        # 1. Empty directory
        with tempfile.TemporaryDirectory() as empty_dir:
            res_empty = self._run_cli("onboard", "--target", empty_dir, "--json")
            self.assertEqual(res_empty.returncode, 0, res_empty.stderr)
            info_empty = json.loads(res_empty.stdout)
            self.assertEqual(info_empty["total_files"], 0)
            self.assertIn("Path A", info_empty["recommended_adoption_path"])

        # 2. Existing unadopted repo with CSS and an oversized source file
        with tempfile.TemporaryDirectory() as existing_dir:
            p = Path(existing_dir)
            (p / "src").mkdir()
            (p / "src" / "monolith.ts").write_text("\n".join(f"export const x{i} = {i};" for i in range(520)), encoding="utf-8")
            (p / "src" / "app.css").write_text(".btn { color: red; }\n", encoding="utf-8")

            res_exist = self._run_cli("onboard", "--target", existing_dir, "--json")
            self.assertEqual(res_exist.returncode, 0, res_exist.stderr)
            info_exist = json.loads(res_exist.stdout)
            self.assertIn("Path B", info_exist["recommended_adoption_path"])
            self.assertTrue(info_exist["has_ui_or_style_files"])
            self.assertEqual(len(info_exist["oversized_files"]), 1)
            self.assertTrue(
                any(p.endswith("docs/contracts/frontend-and-visual-discipline.md") for p in info_exist["required_reading_before_judgment"]),
                info_exist["required_reading_before_judgment"],
            )

        # 2b. Compact single-module repo with tests/ and HTML test fixture (even with its own non-template AGENTS.md/docs/README.md)
        # still recommends minimal start with lean 3-item required reading pointing to template-project rules.
        with tempfile.TemporaryDirectory() as small_dir:
            sp = Path(small_dir)
            (sp / "src").mkdir()
            (sp / "src" / "app.py").write_text("print('hi')\n", encoding="utf-8")
            (sp / "tests" / "fixtures").mkdir(parents=True)
            (sp / "tests" / "test_app.py").write_text("assert True\n", encoding="utf-8")
            (sp / "tests" / "fixtures" / "sample.html").write_text("<p>fixture</p>\n", encoding="utf-8")
            (sp / "AGENTS.md").write_text("# Target's Own Unrelated Agents Doc\n", encoding="utf-8")
            (sp / "docs").mkdir()
            (sp / "docs" / "README.md").write_text("# Target's Own Unrelated Docs Index\n", encoding="utf-8")
            res_small = self._run_cli("onboard", "--target", small_dir, "--json")
            self.assertEqual(res_small.returncode, 0, res_small.stderr)
            info_small = json.loads(res_small.stdout)
            self.assertIn("minimal start", info_small["recommended_adoption_path"])
            self.assertFalse(info_small["has_ui_or_style_files"])
            self.assertEqual(len(info_small["required_reading_before_judgment"]), 3)
            self.assertTrue(all(str(ROOT.resolve()) in r for r in info_small["required_reading_before_judgment"]))
            self.assertFalse(info_small["has_local_scripts"])

        # 3. Already-adopted minimal repo on an older discipline_version stays lean (does not inflate to 7 contracts)
        with tempfile.TemporaryDirectory() as old_adopted_dir:
            p = Path(old_adopted_dir)
            (p / "docs-policy.toml").write_text('version = 2\ndiscipline_version = "2026.01"\n', encoding="utf-8")
            (p / "AGENTS.md").write_text("# Minimal Repo Agreement\n", encoding="utf-8")
            (p / "cli.py").write_text("print('ok')\n", encoding="utf-8")
            res_old = self._run_cli("onboard", "--target", old_adopted_dir, "--json")
            self.assertEqual(res_old.returncode, 0, res_old.stderr)
            info_old = json.loads(res_old.stdout)
            self.assertEqual(info_old["target_discipline_version"], "2026.01")
            self.assertIn("Path C", info_old["recommended_adoption_path"])
            self.assertEqual(len(info_old["required_reading_before_judgment"]), 3)
            self.assertEqual(info_old["required_reading_before_judgment"][0], "AGENTS.md")

        # 4. General concern passes prepare cleanly, and onboard honors harness_paths while scanning non-discipline scripts/
        gen = self._run_cli("prepare", "--concern", "general")
        self.assertEqual(gen.returncode, 0, gen.stderr)
        with tempfile.TemporaryDirectory() as custom_dir:
            p = Path(custom_dir)
            (p / "docs-policy.toml").write_text('[layout]\nharness_paths = ["legacy_vendor"]\n', encoding="utf-8")
            (p / "legacy_vendor").mkdir()
            (p / "legacy_vendor" / "big.py").write_text("x = 1\n" * 520, encoding="utf-8")
            (p / "scripts").mkdir()
            (p / "scripts" / "tool_big.py").write_text("y = 1\n" * 520, encoding="utf-8")
            info_c = json.loads(self._run_cli("onboard", "--target", custom_dir, "--json").stdout)
            oversized = {x["path"] for x in info_c["oversized_files"]}
            self.assertIn("scripts/tool_big.py", oversized)
            self.assertNotIn("legacy_vendor/big.py", oversized)

    def test_init_on_existing_codebase_sets_observed_and_strips_internal_anchors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "src" / "billing").mkdir(parents=True, exist_ok=True)
            (repo / "src" / "billing" / "calc.py").write_text(
                "# Role: Legacy billing calculator.\ndef calc(x: int) -> int:\n    return x + 1\n",
                encoding="utf-8",
            )
            init_proc = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "project.py"), "init", "--target", str(repo), "--name", "Existing Billing", "--lang", "en", "--stage", "usable", "--full", "--self-contained"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(init_proc.returncode, 0, init_proc.stderr)

            policy_path = repo / "docs-policy.toml"
            policy_txt = policy_path.read_text(encoding="utf-8")
            self.assertIn('stage = "observed"', policy_txt)

            for py_file in (repo / "scripts").rglob("*.py"):
                for ln in py_file.read_text(encoding="utf-8").splitlines():
                    self.assertFalse(ln.lstrip().startswith("# Anchors:"), f"Anchor header leaked into {py_file}: {ln}")

            chk_obs = subprocess.run([sys.executable, "-B", str(repo / "scripts" / "check_docs.py")], cwd=repo, capture_output=True, text=True, check=False)
            self.assertEqual(chk_obs.returncode, 0, chk_obs.stdout + chk_obs.stderr)
            chk_strict = subprocess.run([sys.executable, "-B", str(repo / "scripts" / "check_docs.py"), "--strict"], cwd=repo, capture_output=True, text=True, check=False)
            self.assertNotEqual(chk_strict.returncode, 0)
            self.assertIn("unclaimed_source", chk_strict.stdout)

            policy_path.write_text(policy_txt.replace('stage = "observed"', 'stage = "adopted"'), encoding="utf-8")
            chk_adopted = subprocess.run([sys.executable, "-B", str(repo / "scripts" / "check_docs.py")], cwd=repo, capture_output=True, text=True, check=False)
            self.assertNotEqual(chk_adopted.returncode, 0)
            self.assertIn("unclaimed_source", chk_adopted.stdout)

            # Self-run copied read_rules.py onboard inside adopter repo excludes copied governance tools while counting user scripts
            (repo / "scripts" / "deploy.py").write_text("x = 1\n" * 10, encoding="utf-8")
            self_onboard = subprocess.run(
                [sys.executable, "-B", "scripts/read_rules.py", "onboard", "--target", ".", "--json"],
                cwd=repo, capture_output=True, text=True, check=False,
            )
            self.assertEqual(self_onboard.returncode, 0, self_onboard.stderr)
            self_info = json.loads(self_onboard.stdout)
            self.assertLess(self_info["code_and_style_loc"], 200, f"Copied governance scripts leaked into LOC: {self_info}")


if __name__ == "__main__":
    unittest.main()
