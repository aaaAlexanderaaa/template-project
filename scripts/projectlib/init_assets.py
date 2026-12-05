# Role: Starter-file generation and selective vendored asset/skill syncing for `init_repo.py`.
# Out of scope: Policy TOML mutation (init_policy.py), CLI summary formatting (init_repo.py), or HTTP serving.
# Anchors: spec=graph.bootstrap, ADR-002, ADR-014, SRC-049

from __future__ import annotations

import shutil
from pathlib import Path

from .checkout_sanitizer import strip_internal_anchors


def _record(planned: list[tuple[str, str]] | None, action: str, rel: str) -> None:
    if planned is not None:
        planned.append((action, rel))


def write_full_starters(
    target: Path,
    tpl_dir: Path,
    name: str,
    one_liner: str,
    stage: str,
    lang: str,
    has_existing_code: bool,
    has_specs_dir: bool,
    overwrite_starters: bool,
    *,
    dry_run: bool = False,
    planned: list[tuple[str, str]] | None = None,
) -> None:
    arch_target = target / "ARCHITECTURE.md"
    if not arch_target.is_file() or overwrite_starters:
        _record(planned, "update" if arch_target.is_file() else "create", "ARCHITECTURE.md")
        if not dry_run:
            arch_tpl_name = "ARCHITECTURE.zh.md" if lang == "zh" and (tpl_dir / "ARCHITECTURE.zh.md").is_file() else "ARCHITECTURE.md"
            arch_tpl = (
                (tpl_dir / arch_tpl_name)
                .read_text(encoding="utf-8")
                .replace("{{Project Name}}", name)
                .replace("{{项目名称}}", name)
                .replace("{{One-sentence plain description of who uses this system and what core outcome it delivers}}", one_liner)
                .replace("{{用一句话说明系统服务谁、交付什么核心结果}}", one_liner)
                .replace("stage: prototype", f"stage: {stage}")
            )
            arch_target.write_text(arch_tpl, encoding="utf-8")

    spec_dst = target / "docs" / "specs" / "example" / "module.md"
    if not has_existing_code and not spec_dst.is_file() and not has_specs_dir:
        _record(planned, "create", "docs/specs/example/module.md")
        if not dry_run:
            spec_dst.parent.mkdir(parents=True, exist_ok=True)
            mod_tpl_name = "module-spec.zh.md" if lang == "zh" and (tpl_dir / "module-spec.zh.md").is_file() else "module-spec.md"
            mod_summary = "核心示例模块起步说明。" if lang == "zh" else "Core module starter placeholder."
            mod_promise = "实现具体功能时替换为真实对外承诺。" if lang == "zh" else "Replace with the real promise once built."
            mod_title = "示例模块" if lang == "zh" else "Example Module"
            mod_tpl = (
                (tpl_dir / mod_tpl_name)
                .read_text(encoding="utf-8")
                .replace("{{One sentence stating what this module does}}", mod_summary)
                .replace("{{用一句话说明本模块做什么}}", mod_summary)
                .replace("{{Observable guarantee to users or callers}}", mod_promise)
                .replace("{{对用户或调用方可验证的结果承诺}}", mod_promise)
                .replace("{{Module Title}}", mod_title)
                .replace("{{模块名称}}", mod_title)
            )
            spec_dst.write_text(mod_tpl, encoding="utf-8")

    src_dir = target / "src"
    if not has_existing_code and (not src_dir.exists() or not any(src_dir.iterdir())):
        _record(planned, "create", "src/example/__init__.py")
        if not dry_run:
            ex_init = src_dir / "example" / "__init__.py"
            ex_init.parent.mkdir(parents=True, exist_ok=True)
            ex_init.write_text(
                "# Role: Starter example package entry point matching docs/specs/example/module.md.\n"
                "# Out of scope: Business persistence or CLI parsing until replaced by real product code.\n"
                '"""Example starter package."""\n',
                encoding="utf-8",
            )

    tests_dir = target / "tests"
    if not has_existing_code and not any(tests_dir.glob("test_*.py")):
        _record(planned, "create", "tests/test_smoke.py")
        if not dry_run:
            smoke_test = tests_dir / "test_smoke.py"
            smoke_test.parent.mkdir(parents=True, exist_ok=True)
            smoke_test.write_text(
                "# Role: Starter end-to-end smoke test verifying initialized repository layout and example package.\n"
                "from __future__ import annotations\n\n"
                "import unittest\n"
                "from pathlib import Path\n\n"
                "ROOT = Path(__file__).resolve().parents[1]\n\n\n"
                "class StarterRepoSmokeTests(unittest.TestCase):\n"
                "    def test_starter_files_present(self) -> None:\n"
                "        for rel in (\n"
                '            "AGENTS.md",\n'
                '            "ARCHITECTURE.md",\n'
                '            "docs-policy.toml",\n'
                '            "docs/README.md",\n'
                '            "docs/sources.toml",\n'
                '            "docs/work.toml",\n'
                '            "src/example/__init__.py",\n'
                "        ):\n"
                '            self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")\n\n\n'
                'if __name__ == "__main__":\n'
                "    unittest.main()\n",
                encoding="utf-8",
            )

    arch_rules_dst = target / "architecture-rules.toml"
    if (tpl_dir / "architecture-rules.toml").is_file() and (overwrite_starters or not arch_rules_dst.exists()):
        _record(planned, "update" if arch_rules_dst.exists() else "create", "architecture-rules.toml")
        if not dry_run:
            shutil.copy2(tpl_dir / "architecture-rules.toml", arch_rules_dst)


def sync_vendored_assets(
    template_root: Path,
    target: Path,
    tpl_dir: Path,
    lang: str,
    *,
    sync: bool,
    only_existing_files: bool,
    overwrite_starters: bool,
    same_tree: bool,
    has_existing_code: bool,
    has_ui_files: bool,
    sync_scripts: bool,
    sync_web: bool,
    sync_contracts: bool,
    sync_guides: bool,
    sync_templates: bool,
    dry_run: bool = False,
    planned: list[tuple[str, str]] | None = None,
) -> None:
    if sync_scripts and not same_tree:
        scripts_dst = target / "scripts"
        if not dry_run:
            scripts_dst.mkdir(parents=True, exist_ok=True)
        for sname in ("check_docs.py", "project.py", "read_rules.py", "rule_reading.py"):
            src_f, dst_f = template_root / "scripts" / sname, scripts_dst / sname
            if src_f.is_file() and (sync or overwrite_starters or not dst_f.exists()):
                _record(planned, "update" if dst_f.exists() else "create", f"scripts/{sname}")
                if not dry_run:
                    shutil.copy2(src_f, dst_f)
                    dst_f.write_text(strip_internal_anchors(dst_f.read_text(encoding="utf-8"), ".py"), encoding="utf-8")
        projlib_dst = scripts_dst / "projectlib"
        will_replace_projlib = (sync or overwrite_starters) and projlib_dst.exists()
        if will_replace_projlib or not projlib_dst.exists():
            label = "scripts/projectlib/ (+ web/)" if sync_web else "scripts/projectlib/"
            _record(planned, "update" if projlib_dst.exists() else "create", label)
            if not dry_run:
                if will_replace_projlib:
                    shutil.rmtree(projlib_dst)
                ignore_pats = ["__pycache__", "*.pyc", ".DS_Store"]
                if not sync_web:
                    ignore_pats.append("web")
                shutil.copytree(
                    template_root / "scripts" / "projectlib",
                    projlib_dst,
                    ignore=shutil.ignore_patterns(*ignore_pats),
                )
                for copied in projlib_dst.rglob("*"):
                    if copied.is_file() and copied.suffix in (".py", ".js", ".css", ".html"):
                        copied.write_text(strip_internal_anchors(copied.read_text(encoding="utf-8"), copied.suffix), encoding="utf-8")
    elif sync_scripts and same_tree and overwrite_starters:
        _record(planned, "sanitize", "scripts/ (strip internal anchors)")
        if not dry_run:
            for script_file in (target / "scripts").rglob("*"):
                if script_file.is_file() and script_file.suffix in (".py", ".js", ".css", ".html"):
                    script_file.write_text(strip_internal_anchors(script_file.read_text(encoding="utf-8"), script_file.suffix), encoding="utf-8")

    if not same_tree:
        for folder, enabled in (("contracts", sync_contracts), ("guides", sync_guides)):
            if not enabled:
                continue
            src_dir, dst_dir = template_root / "docs" / folder, target / "docs" / folder
            if not src_dir.is_dir():
                continue
            src_mds = sorted(src_dir.glob("*.md"))
            if only_existing_files:
                if not dst_dir.is_dir():
                    continue
                known_non_readme = [fp.name for fp in src_mds if fp.name != "README.md"]
                has_tpl_file = any((dst_dir / n).is_file() for n in known_non_readme)
                if not has_tpl_file:
                    continue
                # If the template folder index (README.md) is kept alongside template files, refresh the
                # full folder set so newly added release files linked from README.md (e.g. release-notes.md)
                # are delivered cleanly on version upgrades; otherwise refresh only individual kept files.
                refresh_full_set = (dst_dir / "README.md").is_file()
                for fp in src_mds:
                    dst_fp = dst_dir / fp.name
                    if refresh_full_set or dst_fp.is_file():
                        _record(planned, "update" if dst_fp.is_file() else "create", f"docs/{folder}/{fp.name}")
                        if not dry_run:
                            shutil.copy2(fp, dst_fp)
            else:
                if not dry_run:
                    dst_dir.mkdir(parents=True, exist_ok=True)
                for fp in src_mds:
                    dst_fp = dst_dir / fp.name
                    if sync or overwrite_starters or not dst_fp.exists():
                        _record(planned, "update" if dst_fp.exists() else "create", f"docs/{folder}/{fp.name}")
                        if not dry_run:
                            shutil.copy2(fp, dst_fp)

    if sync_templates:
        skip_ui_tpls = has_existing_code and not has_ui_files and not same_tree
        for stem in ("adr", "domain-readme", "module-spec", "design-system", "surface-spec", "charter", "adoption-assessment", "independent-review"):
            t_dst = target / "templates" / f"{stem}.md"
            if only_existing_files:
                if not t_dst.is_file():
                    continue
            elif stem in ("design-system", "surface-spec") and skip_ui_tpls and not t_dst.exists():
                continue
            src_name = f"{stem}.zh.md" if lang == "zh" and (tpl_dir / f"{stem}.zh.md").is_file() else f"{stem}.md"
            t_src = tpl_dir / src_name
            if t_src.is_file() and (sync or overwrite_starters or not t_dst.exists()):
                if t_src.resolve() != t_dst.resolve():
                    _record(planned, "update" if t_dst.exists() else "create", f"templates/{stem}.md")
                    if not dry_run:
                        t_dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(t_src, t_dst)
        for raw_tpl in ("architecture-rules.toml", "ci/docs-check.example.yml"):
            t_src, t_dst = tpl_dir / raw_tpl, target / "templates" / raw_tpl
            if only_existing_files and not t_dst.is_file():
                continue
            if t_src.is_file() and (sync or overwrite_starters or not t_dst.exists()):
                if t_src.resolve() != t_dst.resolve():
                    _record(planned, "update" if t_dst.exists() else "create", f"templates/{raw_tpl}")
                    if not dry_run:
                        t_dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(t_src, t_dst)
        if same_tree and overwrite_starters and (target / "templates").is_dir():
            _record(planned, "sanitize", "templates/ (remove starter-only files)")
            if not dry_run:
                for extra_tpl in ("AGENTS.md", "AGENTS.minimal.md", "ARCHITECTURE.md", "docs-readme.md", "sources.toml", "work.toml", "README.md"):
                    (target / "templates" / extra_tpl).unlink(missing_ok=True)
                for zh_tpl in (target / "templates").glob("*.zh.md"):
                    zh_tpl.unlink(missing_ok=True)


def sync_skills(
    template_root: Path,
    target: Path,
    selected_skills: tuple[str, ...],
    *,
    sync: bool,
    overwrite_starters: bool,
    same_tree: bool,
    dry_run: bool = False,
    planned: list[tuple[str, str]] | None = None,
) -> None:
    if same_tree:
        return
    for skill_name in selected_skills:
        sk_src_dir = template_root / ".agents" / "skills" / skill_name
        sk_dst_dir = target / ".agents" / "skills" / skill_name
        if sk_src_dir.is_dir() and (sync or overwrite_starters or not (sk_dst_dir / "SKILL.md").exists()):
            _record(planned, "update" if sk_dst_dir.exists() else "create", f".agents/skills/{skill_name}/")
            if not dry_run:
                if sk_dst_dir.exists():
                    shutil.rmtree(sk_dst_dir)
                shutil.copytree(sk_src_dir, sk_dst_dir, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
