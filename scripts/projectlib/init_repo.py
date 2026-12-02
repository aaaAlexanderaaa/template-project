# Role: Clean repository bootstrap (`project.py init`) and `discipline_version` sync (`--sync`).
# Out of scope: Policy TOML mutation and skill/code detection (init_policy.py), removing template-only content from
# copied checkouts (checkout_sanitizer.py), HTTP serving (server.py), or codebase validation.
# Anchors: spec=perspective.server, ADR-002, ADR-014, SRC-014, SRC-020, SRC-049

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from .checkout_sanitizer import sanitize_copied_checkout, strip_internal_anchors
from .cli_format import fmt_stage
from .init_policy import (
    anchor_review_sha_in_policy,
    build_full_policy,
    build_minimal_policy,
    detect_existing_code,
    ensure_harness_paths_in_toml,
    insert_after_section,
    resolve_skills,
)
from .model import normalize_doc_roots
from .validator import TEMPLATE_REMOTE_SLUG, _normalize_remote, find_hardcoded_versions


def _run_git(target: Path, *args: str) -> str:
    try:
        proc = subprocess.run(
            ["git", "--no-optional-locks", *args],
            cwd=target,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        return proc.stdout.strip() if proc.returncode == 0 else ""
    except OSError:
        return ""


def _is_origin_template_repo(target: Path) -> bool:
    url = _run_git(target, "remote", "get-url", "origin")
    return _normalize_remote(url) == TEMPLATE_REMOTE_SLUG if url else False


def _matches_unmodified_minimal_agents(agents_path: Path, tpl_dir: Path) -> bool:
    if not agents_path.is_file():
        return False
    cur = agents_path.read_text(encoding="utf-8", errors="ignore").strip()
    for cand in ("AGENTS.minimal.md", "AGENTS.minimal.zh.md"):
        p = tpl_dir / cand
        if p.is_file() and cur == p.read_text(encoding="utf-8").strip():
            return True
    return False


def _write_full_starters(
    target: Path,
    tpl_dir: Path,
    name: str,
    one_liner: str,
    stage: str,
    lang: str,
    has_existing_code: bool,
    has_specs_dir: bool,
    overwrite_starters: bool,
) -> None:
    arch_target = target / "ARCHITECTURE.md"
    if not arch_target.is_file() or overwrite_starters:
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
        shutil.copy2(tpl_dir / "architecture-rules.toml", arch_rules_dst)


def _sync_self_contained_assets(
    template_root: Path,
    target: Path,
    tpl_dir: Path,
    lang: str,
    sync: bool,
    overwrite_starters: bool,
    same_tree: bool,
    has_existing_code: bool,
    has_ui_files: bool,
) -> None:
    if not same_tree:
        scripts_dst = target / "scripts"
        scripts_dst.mkdir(parents=True, exist_ok=True)
        for sname in ("check_docs.py", "project.py", "read_rules.py", "rule_reading.py"):
            src_f, dst_f = template_root / "scripts" / sname, scripts_dst / sname
            if src_f.is_file() and (sync or overwrite_starters or not dst_f.exists()):
                shutil.copy2(src_f, dst_f)
                dst_f.write_text(strip_internal_anchors(dst_f.read_text(encoding="utf-8"), ".py"), encoding="utf-8")
        projlib_dst = scripts_dst / "projectlib"
        if (sync or overwrite_starters) and projlib_dst.exists():
            shutil.rmtree(projlib_dst)
        if not projlib_dst.exists():
            shutil.copytree(
                template_root / "scripts" / "projectlib",
                projlib_dst,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
            )
            for copied in projlib_dst.rglob("*"):
                if copied.is_file() and copied.suffix in (".py", ".js", ".css", ".html"):
                    copied.write_text(strip_internal_anchors(copied.read_text(encoding="utf-8"), copied.suffix), encoding="utf-8")
        for folder in ("contracts", "guides"):
            src_dir, dst_dir = template_root / "docs" / folder, target / "docs" / folder
            if src_dir.is_dir():
                dst_dir.mkdir(parents=True, exist_ok=True)
                for fp in src_dir.glob("*.md"):
                    if sync or overwrite_starters or not (dst_dir / fp.name).exists():
                        shutil.copy2(fp, dst_dir / fp.name)
    elif overwrite_starters:
        for script_file in (target / "scripts").rglob("*"):
            if script_file.is_file() and script_file.suffix in (".py", ".js", ".css", ".html"):
                script_file.write_text(strip_internal_anchors(script_file.read_text(encoding="utf-8"), script_file.suffix), encoding="utf-8")

    skip_ui_tpls = has_existing_code and not has_ui_files and not same_tree
    for stem in ("adr", "domain-readme", "module-spec", "design-system", "surface-spec", "charter", "adoption-assessment", "independent-review"):
        t_dst = target / "templates" / f"{stem}.md"
        if stem in ("design-system", "surface-spec") and skip_ui_tpls and not t_dst.exists():
            continue
        src_name = f"{stem}.zh.md" if lang == "zh" and (tpl_dir / f"{stem}.zh.md").is_file() else f"{stem}.md"
        t_src = tpl_dir / src_name
        if t_src.is_file() and (sync or overwrite_starters or not t_dst.exists()):
            t_dst.parent.mkdir(parents=True, exist_ok=True)
            if t_src.resolve() != t_dst.resolve():
                shutil.copy2(t_src, t_dst)
    for raw_tpl in ("architecture-rules.toml", "ci/docs-check.example.yml"):
        t_src, t_dst = tpl_dir / raw_tpl, target / "templates" / raw_tpl
        if t_src.is_file() and (sync or overwrite_starters or not t_dst.exists()):
            t_dst.parent.mkdir(parents=True, exist_ok=True)
            if t_src.resolve() != t_dst.resolve():
                shutil.copy2(t_src, t_dst)
    if same_tree and overwrite_starters and (target / "templates").is_dir():
        for extra_tpl in ("AGENTS.md", "AGENTS.minimal.md", "ARCHITECTURE.md", "docs-readme.md", "sources.toml", "work.toml", "README.md"):
            (target / "templates" / extra_tpl).unlink(missing_ok=True)
        for zh_tpl in (target / "templates").glob("*.zh.md"):
            zh_tpl.unlink(missing_ok=True)


def run_init_command(
    template_root: Path,
    target: Path,
    name: str,
    stage: str,
    lang: str = "en",
    sync: bool = False,
    full: bool = False,
    self_contained: bool = False,
    skills: str | None = None,
) -> int:
    target = target.resolve()
    policy_file = target / "docs-policy.toml"
    is_template_checkout = _is_origin_template_repo(target)
    existing_cfg: dict = {}
    if policy_file.is_file():
        try:
            existing_cfg = tomllib.loads(policy_file.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError):
            existing_cfg = {}
        if existing_cfg.get("project", {}).get("identity") == "template" and is_template_checkout:
            print(
                f"Refusing to overwrite template repository at {target}. Pass `--target /path/to/product-repo`.",
                file=sys.stderr,
            )
            return 1

    target.mkdir(parents=True, exist_ok=True)
    if sync and policy_file.is_file():
        proj_sec = existing_cfg.get("project", {})
        lang = str(proj_sec.get("language", lang)).strip().lower() or lang
        stage = str(proj_sec.get("default_stage", stage)).strip() or stage

    agents_dst = target / "AGENTS.md"
    replace_template_agents = (
        agents_dst.is_file()
        and TEMPLATE_REMOTE_SLUG in agents_dst.read_text(encoding="utf-8", errors="ignore").lower()
    )
    is_copied_checkout = (not is_template_checkout) and (
        existing_cfg.get("project", {}).get("identity") == "template" or replace_template_agents
    )
    if is_copied_checkout and not sync:
        sanitize_copied_checkout(target)

    tpl_dir = template_root / "templates"
    existing_src_dirs, root_files, has_existing_code, has_ui_files = detect_existing_code(target)
    if existing_src_dirs and root_files:
        det_roots = [*existing_src_dirs, *root_files]
    elif existing_src_dirs:
        det_roots = existing_src_dirs
    elif root_files:
        det_roots = root_files
    else:
        det_roots = ["src"]

    existing_has_scripts = (target / "scripts" / "projectlib").is_dir()
    existing_has_full_docs = any((target / p).exists() for p in ("ARCHITECTURE.md", "docs/specs", "docs/sources.toml", "docs/work.toml"))
    if sync:
        do_self_contained = self_contained or existing_has_scripts
        do_full = full or existing_has_full_docs
    else:
        do_full = full or is_copied_checkout
        do_self_contained = self_contained or is_copied_checkout

    selected_skills = resolve_skills(skills, do_self_contained, sync, has_existing_code, has_ui_files, target)
    if selected_skills is None:
        return 1

    tpl_policy = tomllib.loads((template_root / "docs-policy.toml").read_text(encoding="utf-8"))
    tpl_version = str(tpl_policy.get("discipline_version", "unknown"))
    head_sha = _run_git(target, "rev-parse", "--short", "HEAD") if not sync else ""
    has_specs_dir = (target / "docs" / "specs").exists()

    if policy_file.is_file():
        txt = policy_file.read_text(encoding="utf-8")
        if do_full and not sync and not is_copied_checkout and "adoption" not in existing_cfg and "severity" not in existing_cfg:
            prev_roots = list(existing_cfg.get("layout", {}).get("source_roots", [])) or det_roots
            eff_lang = str(existing_cfg.get("project", {}).get("language", lang)).strip().lower() or lang
            eff_stage = str(existing_cfg.get("project", {}).get("default_stage", stage)).strip() or stage
            txt = build_full_policy(template_root, eff_stage, eff_lang, prev_roots, head_sha, has_existing_code, has_specs_dir, do_self_contained)
            policy_file.write_text(txt, encoding="utf-8")
        else:
            txt = re.sub(r'identity\s*=\s*"template"', 'identity = "product"', txt)
            if not sync:
                txt = re.sub(r'default_stage\s*=\s*"[^"]+"', f'default_stage = "{stage}"', txt)
                txt = anchor_review_sha_in_policy(txt, head_sha)
            else:
                if re.search(r"^\s*discipline_version\s*=", txt, flags=re.MULTILINE):
                    txt = re.sub(r'^\s*discipline_version\s*=\s*"[^"]*"', f'discipline_version = "{tpl_version}"', txt, flags=re.MULTILINE)
                elif re.search(r"^\s*version\s*=", txt, flags=re.MULTILINE):
                    txt = re.sub(r"(^\s*version\s*=\s*[^\r\n]+\r?\n)", rf'\1discipline_version = "{tpl_version}"\n', txt, count=1, flags=re.MULTILINE)
                else:
                    txt = f'discipline_version = "{tpl_version}"\n' + txt
            if (is_copied_checkout and not sync) or (re.search(r'source_roots\s*=\s*\[[^\]]*"examples"', txt) and not (target / "examples").is_dir()):
                txt = re.sub(r"source_roots\s*=\s*\[[^\]]*\]", f"source_roots = {json.dumps(det_roots)}", txt, flags=re.S)
            if not sync:
                if re.search(r"^\s*language\s*=", txt, flags=re.MULTILINE):
                    txt = re.sub(r'^\s*language\s*=\s*"[^"]+"', f'language = "{lang}"', txt, flags=re.MULTILINE)
                else:
                    txt = insert_after_section(txt, "project", f'language = "{lang}"\n') or txt
            if has_existing_code and not has_specs_dir:
                txt = re.sub(r'(\[adoption\][^\[]*?^\s*stage\s*=\s*)"adopted"', r'\1"observed"', txt, flags=re.MULTILINE | re.DOTALL)
            policy_file.write_text(ensure_harness_paths_in_toml(txt) if do_self_contained else txt, encoding="utf-8")
    elif do_full:
        txt = build_full_policy(template_root, stage, lang, det_roots, head_sha, has_existing_code, has_specs_dir, do_self_contained)
        policy_file.write_text(txt, encoding="utf-8")
    else:
        txt = build_minimal_policy(tpl_version, name, stage, lang, det_roots, has_existing_code)
        policy_file.write_text(ensure_harness_paths_in_toml(txt) if do_self_contained else txt, encoding="utf-8")

    overwrite_starters = is_copied_checkout and not sync
    had_agents = agents_dst.is_file()
    had_doc_readme = (target / "docs" / "README.md").is_file()
    upgrade_minimal_agents = do_full and not sync and _matches_unmodified_minimal_agents(agents_dst, tpl_dir)

    if do_full:
        copy_map: tuple[tuple[str, str], ...] = (
            ("AGENTS.zh.md" if lang == "zh" else "AGENTS.md", "AGENTS.md"),
            ("docs-readme.zh.md" if lang == "zh" else "docs-readme.md", "docs/README.md"),
            ("sources.toml", "docs/sources.toml"),
            ("work.toml", "docs/work.toml"),
        )
    else:
        copy_map = (("AGENTS.minimal.zh.md" if lang == "zh" else "AGENTS.minimal.md", "AGENTS.md"),)

    for tpl_name, dst_rel in copy_map:
        dst = target / dst_rel
        src_tpl = tpl_dir / tpl_name
        if not src_tpl.is_file() and tpl_name.endswith(".zh.md"):
            src_tpl = tpl_dir / tpl_name.replace(".zh.md", ".md")
        should_write = (
            (not dst.is_file())
            or overwrite_starters
            or (dst_rel == "AGENTS.md" and (replace_template_agents or upgrade_minimal_agents))
        )
        if should_write and src_tpl.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            content = src_tpl.read_text(encoding="utf-8")
            if lang == "zh" and dst_rel == "docs/sources.toml":
                content = content.replace('context = "Initial project goal"', 'context = "初始项目目标"')
                content = content.replace("Replace with the owner's exact verbatim request.", "请替换为项目负责人的真实需求原话。")
            elif dst_rel == "docs/work.toml":
                if lang == "zh":
                    content = content.replace('name = "Initial Usable Slice"', 'name = "首个可用版本"')
                    content = content.replace('title = "Deliver core module vertical slice"', 'title = "完成核心模块端到端功能"')
                if has_existing_code:
                    content = content.replace('domain = "example"', 'domain = "codebase"')
                    content = content.replace('specs = ["example.module"]', 'specs = []')
            dst.write_text(content, encoding="utf-8")

    one_liner = f"{name} 系统说明。" if lang == "zh" else f"{name} application."
    readme_dst = target / "README.md"
    if not sync and ((not readme_dst.is_file() and not has_existing_code) or overwrite_starters):
        if do_full:
            readme_body = (
                f"# {name}\n\n{one_liner}\n\n- 架构说明：[ARCHITECTURE.md](ARCHITECTURE.md)\n- 文档索引：[docs/README.md](docs/README.md)\n"
                if lang == "zh"
                else f"# {name}\n\n{one_liner}\n\n- Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)\n- Docs index: [docs/README.md](docs/README.md)\n"
            )
        else:
            readme_body = (
                f"# {name}\n\n{one_liner}\n\n- 协作与工程约定：[AGENTS.md](AGENTS.md)\n"
                if lang == "zh"
                else f"# {name}\n\n{one_liner}\n\n- Working agreement: [AGENTS.md](AGENTS.md)\n"
            )
        readme_dst.write_text(readme_body, encoding="utf-8")

    if do_full and not sync:
        _write_full_starters(target, tpl_dir, name, one_liner, stage, lang, has_existing_code, has_specs_dir, overwrite_starters)

    same_tree = target == template_root.resolve()
    if do_self_contained:
        _sync_self_contained_assets(template_root, target, tpl_dir, lang, sync, overwrite_starters, same_tree, has_existing_code, has_ui_files)

    if not same_tree:
        for skill_name in selected_skills:
            sk_src = template_root / ".agents" / "skills" / skill_name / "SKILL.md"
            sk_dst = target / ".agents" / "skills" / skill_name / "SKILL.md"
            if sk_src.is_file() and (sync or overwrite_starters or not sk_dst.exists()):
                sk_dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(sk_src, sk_dst)

    _print_init_summary(
        template_root=template_root,
        target=target,
        name=name,
        stage=stage,
        lang=lang,
        sync=sync,
        do_full=do_full,
        do_self_contained=do_self_contained,
        tpl_version=tpl_version,
        existing_cfg=existing_cfg,
        kept_agents=had_agents and not replace_template_agents and not upgrade_minimal_agents,
        kept_doc_readme=had_doc_readme and not overwrite_starters,
    )
    return 0


def _print_init_summary(
    *,
    template_root: Path,
    target: Path,
    name: str,
    stage: str,
    lang: str,
    sync: bool,
    do_full: bool,
    do_self_contained: bool,
    tpl_version: str,
    existing_cfg: dict,
    kept_agents: bool,
    kept_doc_readme: bool,
) -> None:
    ag_name = ("AGENTS.zh.md" if lang == "zh" else "AGENTS.md") if do_full else ("AGENTS.minimal.zh.md" if lang == "zh" else "AGENTS.minimal.md")
    tpl_ag = (template_root / "templates" / ag_name).resolve()
    tpl_doc_readme = (template_root / "templates" / ("docs-readme.zh.md" if lang == "zh" else "docs-readme.md")).resolve()
    rel_notes = (template_root / "docs" / "guides" / "release-notes.md").resolve()
    if sync:
        legacy_severity = "startup_disclaimers" in (existing_cfg.get("severity") or {})
        doc_roots = list(normalize_doc_roots(existing_cfg.get("layout", {}).get("doc_roots", [])))
        stale = find_hardcoded_versions(target, doc_roots=doc_roots)
        mode_zh = "仓内自包含脚本" if do_self_contained else "外部 --root 工具"
        mode_en = "self-contained scripts" if do_self_contained else "external --root tools"
        if lang == "zh":
            print(f"已同步工程纪律：{target}（版本={tpl_version}，阶段={fmt_stage(stage, 'zh')}，模式={mode_zh}）。")
            if kept_agents:
                print(f"提示：已保留目标仓库现有的 AGENTS.md。请对照模板文件 {tpl_ag}，合并新增或改写的规则。")
            if do_full and kept_doc_readme:
                print(f"提示：已保留目标仓库现有的 docs/README.md。如需同步语言规范更新，可对照 {tpl_doc_readme}。")
            print(f"提示：版本变更说明见 {rel_notes}。")
            if legacy_severity:
                print("提示：docs-policy.toml 中的旧键 startup_disclaimers 已由 disclaimer_phrases、plain_language_jargon 和 project_language_mismatch 替代，可按需清理。")
            if stale:
                print("提示：以下位置仍写死了 discipline_version。版本号只记录在 docs-policy.toml，请改为指向该文件（check_docs.py 会把它们报为错误）：")
                for rel_md, ln_md, ver in stale:
                    print(f"  - {rel_md}:{ln_md}（{ver}）")
        else:
            print(f"Synced engineering discipline in {target} (discipline_version={tpl_version}, {fmt_stage(stage, lang)}, {mode_en}).")
            if kept_agents:
                print(f"Note: preserved existing AGENTS.md; compare it with {tpl_ag} and merge new or rewritten rules.")
            if do_full and kept_doc_readme:
                print(f"Note: preserved existing docs/README.md; compare it with {tpl_doc_readme} when updating language rules.")
            print(f"Note: review release notes since your prior version in {rel_notes}.")
            if legacy_severity:
                print("Note: legacy severity key `startup_disclaimers` in docs-policy.toml was replaced by `disclaimer_phrases`, `plain_language_jargon`, and `project_language_mismatch`.")
            if stale:
                print("Note: these lines still hardcode discipline_version. The value lives only in docs-policy.toml; point there instead (check_docs.py reports them as errors):")
                for rel_md, ln_md, ver in stale:
                    print(f"  - {rel_md}:{ln_md} ({ver})")
        return

    layout_zh = "多模块完整骨架" if do_full else "精简起步"
    tool_zh = "仓内自包含脚本" if do_self_contained else "外部 --root 工具"
    layout_en = "full multi-module docs" if do_full else "minimal start"
    tool_en = "self-contained scripts" if do_self_contained else "external --root tools"
    if lang == "zh":
        print(f"已初始化产品仓库：{target}（名称={name}，阶段={fmt_stage(stage, 'zh')}，结构={layout_zh}，工具={tool_zh}）。")
        if not do_self_contained:
            print(f"提示：未向目标仓库复制脚本；可通过 `python3 {(template_root / 'scripts' / 'check_docs.py').resolve()} --root {target}` 从外部校验。")
    else:
        print(f"Initialized product repository in {target} (name={name}, {fmt_stage(stage, lang)}, {layout_en}, {tool_en}).")
        if not do_self_contained:
            print(f"Note: scripts were kept external; run `python3 {(template_root / 'scripts' / 'check_docs.py').resolve()} --root {target}` to validate.")
