# Role: Clean repository bootstrap (`project.py init`) and `discipline_version` sync (`--sync`) orchestration.
# Out of scope: Policy TOML mutation (init_policy.py), starter/vendored asset writing (init_assets.py),
# template checkout sanitization (checkout_sanitizer.py), HTTP serving (server.py), or codebase validation.
# Anchors: spec=graph.bootstrap, ADR-002, ADR-014, SRC-014, SRC-020, SRC-049

from __future__ import annotations

import subprocess
import sys
import tomllib
from pathlib import Path

from .checkout_sanitizer import sanitize_copied_checkout
from .frontmatter import parse_frontmatter
from .init_assets import sync_skills, sync_vendored_assets, write_full_starters
from .init_policy import detect_existing_code, resolve_skills, write_or_update_policy
from .model import fmt_stage, normalize_doc_roots
from .validator import TEMPLATE_REMOTE_SLUG, _normalize_remote, find_hardcoded_versions


def _run_git(target: Path, *args: str) -> str:
    if not target.is_dir():
        return ""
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


def _read_arch_name(target: Path) -> str:
    arch = target / "ARCHITECTURE.md"
    if not arch.is_file():
        return ""
    try:
        meta, _, _ = parse_frontmatter(arch.read_text(encoding="utf-8", errors="ignore"))
    except OSError:
        return ""
    return str(meta.get("name", "")).strip()


def run_init_command(
    template_root: Path,
    target: Path,
    name: str | None = None,
    stage: str | None = None,
    lang: str | None = None,
    sync: bool = False,
    full: bool = False,
    self_contained: bool = False,
    with_web: bool = False,
    skills: str | None = None,
    dry_run: bool = False,
) -> int:
    target = target.resolve()
    planned: list[tuple[str, str]] = []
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

    if not dry_run:
        target.mkdir(parents=True, exist_ok=True)
    proj_sec = existing_cfg.get("project", {}) if policy_file.is_file() else {}
    is_template_identity = str(proj_sec.get("identity", "")).strip() == "template"

    agents_dst = target / "AGENTS.md"
    replace_template_agents = (
        agents_dst.is_file()
        and TEMPLATE_REMOTE_SLUG in agents_dst.read_text(encoding="utf-8", errors="ignore").lower()
    )
    is_copied_checkout = (not is_template_checkout) and (is_template_identity or replace_template_agents)
    if is_copied_checkout and not sync:
        if dry_run:
            planned.append(("sanitize", "template-project internal domains, ADRs, and examples"))
        else:
            sanitize_copied_checkout(target)

    existing_name = "" if is_template_identity or is_copied_checkout else (str(proj_sec.get("name", "")).strip() or _read_arch_name(target))
    existing_lang = "" if is_template_identity else str(proj_sec.get("language", "")).strip().lower()
    existing_stage = "" if is_template_identity else str(proj_sec.get("default_stage", "")).strip()

    eff_name = (name if name is not None else existing_name) or "New Project"
    eff_lang = (lang.strip().lower() if lang is not None else existing_lang) or "en"
    eff_stage = (stage.strip() if stage is not None else existing_stage) or "prototype"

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
    existing_has_web = (target / "scripts" / "projectlib" / "web").is_dir()
    existing_has_full_docs = any((target / p).exists() for p in ("ARCHITECTURE.md", "docs/specs", "docs/domains", "docs/sources.toml", "docs/work.toml"))
    explicit_vendor = self_contained or with_web or is_copied_checkout
    if sync:
        do_self_contained = explicit_vendor or existing_has_scripts
        do_full = full or existing_has_full_docs
        do_with_web = with_web or existing_has_web
    else:
        do_full = full or is_copied_checkout
        do_self_contained = explicit_vendor
        do_with_web = with_web or is_copied_checkout

    sync_contracts = explicit_vendor or (sync and (target / "docs" / "contracts").is_dir())
    sync_guides = explicit_vendor or (sync and (target / "docs" / "guides").is_dir())
    sync_templates = explicit_vendor or (sync and (target / "templates").is_dir())
    only_existing_files = sync and not explicit_vendor

    selected_skills = resolve_skills(skills, explicit_vendor, sync, has_existing_code, has_ui_files, target)
    if selected_skills is None:
        return 1

    tpl_policy = tomllib.loads((template_root / "docs-policy.toml").read_text(encoding="utf-8"))
    tpl_version = str(tpl_policy.get("discipline_version", "unknown"))
    head_sha = _run_git(target, "rev-parse", "--short", "HEAD") if not sync else ""
    has_specs_dir = (target / "docs" / "specs").exists() or (target / "docs" / "domains").exists()

    write_or_update_policy(
        template_root=template_root,
        target=target,
        policy_file=policy_file,
        existing_cfg=existing_cfg,
        tpl_version=tpl_version,
        eff_name=eff_name,
        write_name=(name is not None) or bool(existing_name) or is_copied_checkout,
        eff_stage=eff_stage,
        eff_lang=eff_lang,
        det_roots=det_roots,
        head_sha=head_sha,
        sync=sync,
        do_full=do_full,
        ensure_harness=do_self_contained or existing_has_scripts,
        is_copied_checkout=is_copied_checkout,
        has_existing_code=has_existing_code,
        has_specs_dir=has_specs_dir,
        dry_run=dry_run,
        planned=planned,
    )

    overwrite_starters = is_copied_checkout and not sync
    had_agents = agents_dst.is_file()
    had_doc_readme = (target / "docs" / "README.md").is_file()
    upgrade_minimal_agents = do_full and not sync and _matches_unmodified_minimal_agents(agents_dst, tpl_dir)

    if not sync:
        if do_full:
            copy_map: tuple[tuple[str, str], ...] = (
                ("AGENTS.zh.md" if eff_lang == "zh" else "AGENTS.md", "AGENTS.md"),
                ("docs-readme.zh.md" if eff_lang == "zh" else "docs-readme.md", "docs/README.md"),
                ("sources.toml", "docs/sources.toml"),
                ("work.toml", "docs/work.toml"),
            )
        else:
            copy_map = (("AGENTS.minimal.zh.md" if eff_lang == "zh" else "AGENTS.minimal.md", "AGENTS.md"),)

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
                planned.append(("update" if dst.is_file() else "create", dst_rel))
                if not dry_run:
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    content = src_tpl.read_text(encoding="utf-8")
                    if eff_lang == "zh" and dst_rel == "docs/sources.toml":
                        content = content.replace('context = "Initial project goal"', 'context = "初始项目目标"')
                        content = content.replace("Replace with the owner's exact verbatim request.", "请替换为项目负责人的真实需求原话。")
                    elif dst_rel == "docs/work.toml":
                        if eff_lang == "zh":
                            content = content.replace('name = "Initial Usable Slice"', 'name = "首个可用版本"')
                            content = content.replace('title = "Deliver core module vertical slice"', 'title = "完成核心模块端到端功能"')
                        if has_existing_code:
                            content = content.replace('domain = "example"', 'domain = "codebase"')
                            content = content.replace('specs = ["example.module"]', 'specs = []')
                    dst.write_text(content, encoding="utf-8")

        one_liner = f"{eff_name} 系统说明。" if eff_lang == "zh" else f"{eff_name} application."
        readme_dst = target / "README.md"
        if (not readme_dst.is_file() and not has_existing_code) or overwrite_starters:
            planned.append(("update" if readme_dst.is_file() else "create", "README.md"))
            if not dry_run:
                if do_full:
                    readme_body = (
                        f"# {eff_name}\n\n{one_liner}\n\n- 架构说明：[ARCHITECTURE.md](ARCHITECTURE.md)\n- 文档索引：[docs/README.md](docs/README.md)\n"
                        if eff_lang == "zh"
                        else f"# {eff_name}\n\n{one_liner}\n\n- Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)\n- Docs index: [docs/README.md](docs/README.md)\n"
                    )
                else:
                    readme_body = (
                        f"# {eff_name}\n\n{one_liner}\n\n- 协作与工程约定：[AGENTS.md](AGENTS.md)\n"
                        if eff_lang == "zh"
                        else f"# {eff_name}\n\n{one_liner}\n\n- Working agreement: [AGENTS.md](AGENTS.md)\n"
                    )
                readme_dst.write_text(readme_body, encoding="utf-8")

        if do_full:
            write_full_starters(
                target,
                tpl_dir,
                eff_name,
                one_liner,
                eff_stage,
                eff_lang,
                has_existing_code,
                has_specs_dir,
                overwrite_starters,
                dry_run=dry_run,
                planned=planned,
            )

    same_tree = target == template_root.resolve()
    if any((do_self_contained, sync_contracts, sync_guides, sync_templates)):
        sync_vendored_assets(
            template_root,
            target,
            tpl_dir,
            eff_lang,
            sync=sync,
            only_existing_files=only_existing_files,
            overwrite_starters=overwrite_starters,
            same_tree=same_tree,
            has_existing_code=has_existing_code,
            has_ui_files=has_ui_files,
            sync_scripts=do_self_contained,
            sync_web=do_with_web,
            sync_contracts=sync_contracts,
            sync_guides=sync_guides,
            sync_templates=sync_templates,
            dry_run=dry_run,
            planned=planned,
        )

    sync_skills(
        template_root,
        target,
        selected_skills,
        sync=sync,
        overwrite_starters=overwrite_starters,
        same_tree=same_tree,
        dry_run=dry_run,
        planned=planned,
    )

    if dry_run:
        _print_dry_run_summary(
            target=target,
            lang=eff_lang,
            sync=sync,
            tpl_version=tpl_version,
            planned=planned,
            kept_agents=had_agents and not replace_template_agents and not upgrade_minimal_agents,
        )
        return 0

    _print_init_summary(
        template_root=template_root,
        target=target,
        name=eff_name,
        stage=eff_stage,
        lang=eff_lang,
        sync=sync,
        do_full=do_full,
        do_self_contained=do_self_contained or existing_has_scripts,
        do_with_web=do_with_web or existing_has_web,
        tpl_version=tpl_version,
        existing_cfg=existing_cfg,
        kept_agents=had_agents and not replace_template_agents and not upgrade_minimal_agents,
        kept_doc_readme=had_doc_readme and not overwrite_starters,
    )
    return 0


def _print_dry_run_summary(
    *,
    target: Path,
    lang: str,
    sync: bool,
    tpl_version: str,
    planned: list[tuple[str, str]],
    kept_agents: bool,
) -> None:
    verb = ("同步计划" if sync else "初始化计划") if lang == "zh" else ("Sync preview" if sync else "Init preview")
    if lang == "zh":
        print(f"[仅预览，未修改文件] {verb}：{target}（版本={tpl_version}）")
        if not planned:
            print("  无待创建或待更新文件。")
        else:
            labels = {"create": "新增", "update": "更新", "sanitize": "清理"}
            for action, rel in planned:
                print(f"  - [{labels.get(action, action)}] {rel}")
        if kept_agents:
            print("提示：将保留目标仓库现有的 AGENTS.md。")
    else:
        print(f"[Dry run, no files modified] {verb}: {target} (discipline_version={tpl_version})")
        if not planned:
            print("  No files would be created or updated.")
        else:
            for action, rel in planned:
                print(f"  - [{action}] {rel}")
        if kept_agents:
            print("Note: existing AGENTS.md would be preserved.")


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
    do_with_web: bool,
    tpl_version: str,
    existing_cfg: dict,
    kept_agents: bool,
    kept_doc_readme: bool,
) -> None:
    ag_name = ("AGENTS.zh.md" if lang == "zh" else "AGENTS.md") if do_full else ("AGENTS.minimal.zh.md" if lang == "zh" else "AGENTS.minimal.md")
    tpl_ag = (template_root / "templates" / ag_name).resolve()
    tpl_doc_readme = (template_root / "templates" / ("docs-readme.zh.md" if lang == "zh" else "docs-readme.md")).resolve()
    rel_notes = (template_root / "docs" / "guides" / "release-notes.md").resolve()
    mode_zh = ("仓内脚本+网页" if do_with_web else "仓内纯检查脚本") if do_self_contained else "外部 --root 工具"
    mode_en = ("self-contained scripts + web" if do_with_web else "self-contained CLI scripts") if do_self_contained else "external --root tools"
    if sync:
        legacy_severity = "startup_disclaimers" in (existing_cfg.get("severity") or {})
        doc_roots = list(normalize_doc_roots(existing_cfg.get("layout", {}).get("doc_roots", [])))
        stale = find_hardcoded_versions(target, doc_roots=doc_roots)
        if lang == "zh":
            print(f"已同步工程纪律：{target}（版本={tpl_version}，阶段={fmt_stage(stage, 'zh')}，模式={mode_zh}）。")
            if kept_agents:
                print(f"提示：已保留目标仓库现有的 AGENTS.md。请对照模板文件 {tpl_ag}，合并新增或改写的规则。")
            if do_full and kept_doc_readme:
                print(f"提示：已保留目标仓库现有的 docs/README.md。如需同步语言规范更新，可对照 {tpl_doc_readme}。")
            print(f"提示：版本变更说明见 {rel_notes}。")
            if legacy_severity:
                print("提示：docs-policy.toml 中的旧键 startup_disclaimers 已由 disclaimer_phrases 和 project_language_mismatch 替代，可按需清理。")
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
                print("Note: legacy severity key `startup_disclaimers` in docs-policy.toml was replaced by `disclaimer_phrases` and `project_language_mismatch`.")
            if stale:
                print("Note: these lines still hardcode discipline_version. The value lives only in docs-policy.toml; point there instead (check_docs.py reports them as errors):")
                for rel_md, ln_md, ver in stale:
                    print(f"  - {rel_md}:{ln_md} ({ver})")
        return

    layout_zh = "多模块完整骨架" if do_full else "精简起步"
    layout_en = "full multi-module docs" if do_full else "minimal start"
    merge_hint_zh = "如需补齐完整规则，请对照" if do_full else "如需合并模板约定，请对照"
    merge_hint_en = "compare it with"
    merge_tail_en = "if you want to merge full-structure triggers." if do_full else "if you want to merge starter rules."
    if lang == "zh":
        print(f"已初始化产品仓库：{target}（名称={name}，阶段={fmt_stage(stage, 'zh')}，结构={layout_zh}，工具={mode_zh}）。")
        if kept_agents:
            print(f"提示：已保留目标仓库现有的 AGENTS.md；{merge_hint_zh} {tpl_ag} 合并。")
        if not do_self_contained:
            print(f"提示：未向目标仓库复制脚本；可通过 `python3 {(template_root / 'scripts' / 'check_docs.py').resolve()} --root {target}` 从外部校验。")
    else:
        print(f"Initialized product repository in {target} (name={name}, {fmt_stage(stage, lang)}, {layout_en}, {mode_en}).")
        if kept_agents:
            print(f"Note: preserved existing AGENTS.md; {merge_hint_en} {tpl_ag} {merge_tail_en}")
        if not do_self_contained:
            print(f"Note: scripts were kept external; run `python3 {(template_root / 'scripts' / 'check_docs.py').resolve()} --root {target}` to validate.")
