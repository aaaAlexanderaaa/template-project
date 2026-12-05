# Role: Policy TOML generation/mutation, target code/UI detection, and skill selection helpers for `init_repo.py`.
# Out of scope: Copying template/script files, sanitizing template checkouts, or printing CLI summaries.
# Anchors: spec=graph.bootstrap, ADR-002, ADR-014, SRC-049

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from .import_scanner import SOURCE_EXTS, STYLE_EXTS

CODE_EXTS = SOURCE_EXTS | STYLE_EXTS | {".java", ".rb", ".c", ".cpp", ".cs", ".swift", ".kt"}
UI_EXTS = STYLE_EXTS | {".html", ".tsx", ".jsx", ".vue", ".svelte"}
NON_CODE_DIRS = {".git", "docs", "templates", "tests", "archive", "tmp", ".agents", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
COPIED_TOOL_FILES = {"scripts/project.py", "scripts/check_docs.py", "scripts/read_rules.py", "scripts/rule_reading.py"}
DOWNSTREAM_TOOL_HARNESS = (
    "scripts/projectlib",
    "scripts/project.py",
    "scripts/check_docs.py",
    "scripts/read_rules.py",
    "scripts/rule_reading.py",
)
CORE_SKILLS = ("grill", "onboard-discipline", "problem-framing", "deep-research", "frontend-design-engineering", "information-architecture")
ALL_KNOWN_SKILLS = (*CORE_SKILLS, "clean-chatgpt-flavor", "plain-chinese-writing")


def insert_after_section(txt: str, section: str, block: str) -> str | None:
    m = re.search(rf"^\[{re.escape(section)}\][ \t]*(?:#[^\r\n]*)?(?:\r?\n|$)", txt, flags=re.M)
    if not m:
        return None
    hdr = m.group(0) if m.group(0).endswith("\n") else m.group(0) + "\n"
    return txt[: m.start()] + hdr + block + txt[m.end() :]


def anchor_review_sha_in_policy(txt: str, head_sha: str) -> str:
    cleaned = re.sub(r'^\s*review_anchor_sha\s*=\s*(?:"[^"]*"|\'[^\']*\')\r?\n?', "", txt, flags=re.MULTILINE)
    if not head_sha:
        return cleaned
    return insert_after_section(cleaned, "collaboration", f'review_anchor_sha = "{head_sha}"\n') or cleaned


def detect_existing_code(target: Path) -> tuple[list[str], list[str], bool, bool]:
    if not target.is_dir():
        return [], [], False, False
    has_copied_scripts = (target / "scripts" / "projectlib").is_dir()
    src_dirs: list[str] = []
    has_ui = False
    for entry in sorted(target.iterdir()):
        if not entry.is_dir() or entry.name.startswith(".") or entry.name in NON_CODE_DIRS:
            continue
        found_code = False
        for fp in entry.rglob("*"):
            if not fp.is_file():
                continue
            ext = fp.suffix.lower()
            if ext not in CODE_EXTS:
                continue
            rel = fp.relative_to(target).as_posix()
            if has_copied_scripts and (rel in COPIED_TOOL_FILES or rel.startswith("scripts/projectlib/")):
                continue
            found_code = True
            if ext in UI_EXTS:
                has_ui = True
        if found_code:
            src_dirs.append(entry.name)
    root_files: list[str] = []
    for p in sorted(target.iterdir()):
        if p.is_file() and p.suffix.lower() in CODE_EXTS:
            root_files.append(p.name)
            if p.suffix.lower() in UI_EXTS:
                has_ui = True
    return src_dirs, root_files, bool(src_dirs or root_files), has_ui


def _find_toml_array_end(txt: str, open_idx: int) -> tuple[int, int, str | None] | None:
    i, n, depth, last_sig_ch, last_token_end = open_idx, len(txt), 0, None, open_idx
    while i < n:
        ch = txt[i]
        if ch == "#":
            nl = txt.find("\n", i)
            i = n if nl < 0 else nl + 1
            continue
        if ch in ('"', "'"):
            delim = txt[i : i + 3] if txt[i : i + 3] in ('"""', "'''") else ch
            i += len(delim)
            while i < n:
                if delim[0] == '"' and txt[i] == "\\":
                    i += 2
                    continue
                if txt.startswith(delim, i):
                    i += len(delim)
                    break
                i += 1
            if depth == 0:
                last_sig_ch, last_token_end = delim[-1], i
            continue
        if ch in " \t\r\n":
            i += 1
            continue
        if ch == "[":
            depth += 1
        elif ch == "]":
            if depth == 0:
                return i, last_token_end, last_sig_ch
            depth -= 1
        if depth == 0:
            last_sig_ch, last_token_end = ch, i + 1
        i += 1
    return None


def ensure_harness_paths_in_toml(txt: str) -> str:
    m = re.search(r"^[ \t]*harness_paths[ \t]*=[ \t]*\[", txt, flags=re.M)
    if not m or (span := _find_toml_array_end(txt, m.end())) is None:
        all_hps = ("tests", "templates", "archive", "docs", ".agents", "tmp", *DOWNSTREAM_TOOL_HARNESS)
        hp_block = "harness_paths = [\n" + "".join(f'  "{hp}",\n' for hp in all_hps) + "]\n"
        updated = insert_after_section(txt, "layout", hp_block)
        if updated is not None:
            return updated
        sep = "" if (not txt or txt.endswith("\n")) else "\n"
        return txt + f"{sep}\n[layout]\n{hp_block}"
    close_idx, last_token_end, last_sig_ch = span
    open_idx = m.end()
    body = txt[open_idx:close_idx]
    missing = [hp for hp in DOWNSTREAM_TOOL_HARNESS if f'"{hp}"' not in body and f"'{hp}'" not in body]
    if not missing:
        return txt
    if last_sig_ch is not None and last_sig_ch != ",":
        rel_cut = last_token_end - open_idx
        body = body[:rel_cut] + "," + body[rel_cut:]
    body_trimmed = body.rstrip(" \t")
    close_indent = body[len(body_trimmed) :]
    if not body_trimmed.endswith("\n"):
        body_trimmed += "\n"
    ins = "".join(f'  "{hp}",\n' for hp in missing)
    return txt[:open_idx] + body_trimmed + ins + close_indent + txt[close_idx:]


def build_minimal_policy(
    tpl_version: str,
    name: str,
    stage: str,
    lang: str,
    det_roots: list[str],
    has_existing_code: bool,
) -> str:
    lines = [
        "version = 2",
        f'discipline_version = "{tpl_version}"',
        "",
        "[project]",
        'identity = "product"',
        f"name = {json.dumps(name, ensure_ascii=False)}",
        f'language = "{lang}"',
        f'default_stage = "{stage}"',
    ]
    if has_existing_code:
        lines.extend(["", "[layout]", f"source_roots = {json.dumps(det_roots)}"])
    return "\n".join(lines) + "\n"


def build_full_policy(
    template_root: Path,
    name: str,
    stage: str,
    lang: str,
    det_roots: list[str],
    head_sha: str,
    has_existing_code: bool,
    has_specs_dir: bool,
    do_self_contained: bool,
) -> str:
    base_policy = (template_root / "docs-policy.toml").read_text(encoding="utf-8")
    base_policy = base_policy.replace(
        'identity = "template"',
        f'identity = "product"\nname = {json.dumps(name, ensure_ascii=False)}\nlanguage = "{lang}"',
    )
    base_policy = base_policy.replace('default_stage = "stable"', f'default_stage = "{stage}"')
    base_policy = re.sub(r"source_roots\s*=\s*\[[^\]]*\]", f"source_roots = {json.dumps(det_roots)}", base_policy, flags=re.S)
    base_policy = anchor_review_sha_in_policy(base_policy, head_sha)
    if has_existing_code and not has_specs_dir:
        base_policy = re.sub(r'(\[adoption\][^\[]*?^\s*stage\s*=\s*)"adopted"', r'\1"observed"', base_policy, flags=re.MULTILINE | re.DOTALL)
    return ensure_harness_paths_in_toml(base_policy) if do_self_contained else base_policy


def _set_project_key(txt: str, key: str, value_toml: str) -> str:
    pat = re.compile(rf'^([ \t]*{re.escape(key)}[ \t]*=[ \t]*)[^\r\n]+', flags=re.MULTILINE)
    if pat.search(txt):
        return pat.sub(lambda m: f"{m.group(1)}{value_toml}", txt, count=1)
    return insert_after_section(txt, "project", f"{key} = {value_toml}\n") or txt


def _upgrade_minimal_policy_in_place(
    txt: str,
    *,
    template_root: Path,
    existing_cfg: dict,
    eff_name: str,
    write_name: bool = True,
    eff_stage: str,
    eff_lang: str,
    det_roots: list[str],
    head_sha: str,
    has_existing_code: bool,
    has_specs_dir: bool,
    ensure_harness: bool,
) -> str:
    """Append missing full-mode sections to a minimal docs-policy.toml without discarding user settings."""
    txt = re.sub(r'identity\s*=\s*"template"', 'identity = "product"', txt)
    if write_name:
        txt = _set_project_key(txt, "name", json.dumps(eff_name, ensure_ascii=False))
    txt = _set_project_key(txt, "language", f'"{eff_lang}"')
    txt = _set_project_key(txt, "default_stage", f'"{eff_stage}"')

    tpl_txt = (template_root / "docs-policy.toml").read_text(encoding="utf-8")
    sections: dict[str, str] = {}
    for chunk in re.split(r"(?m)(?=^\[[^\]]+\])", tpl_txt):
        m = re.match(r"^\[([^\]]+)\]", chunk.strip())
        if m:
            sections[m.group(1).strip()] = chunk.strip() + "\n"

    prev_roots = list(existing_cfg.get("layout", {}).get("source_roots", [])) or det_roots
    if "layout" not in existing_cfg and "layout" in sections:
        lay = re.sub(r"source_roots\s*=\s*\[[^\]]*\]", f"source_roots = {json.dumps(prev_roots)}", sections["layout"], flags=re.S)
        txt = txt.rstrip() + "\n\n" + lay
    elif "layout" in existing_cfg and "source_roots" not in existing_cfg["layout"]:
        txt = insert_after_section(txt, "layout", f"source_roots = {json.dumps(prev_roots)}\n") or txt

    for sec_name in ("collaboration", "adoption", "budgets", "commands", "severity"):
        if sec_name in existing_cfg or sec_name not in sections:
            continue
        sec_block = sections[sec_name]
        if sec_name == "collaboration":
            sec_block = anchor_review_sha_in_policy(sec_block, head_sha)
        elif sec_name == "adoption" and has_existing_code and not has_specs_dir:
            sec_block = re.sub(r'(^\s*stage\s*=\s*)"adopted"', r'\1"observed"', sec_block, flags=re.MULTILINE)
        txt = txt.rstrip() + "\n\n" + sec_block

    if "collaboration" in existing_cfg and "review_anchor_sha" not in existing_cfg["collaboration"] and head_sha:
        txt = anchor_review_sha_in_policy(txt, head_sha)

    return ensure_harness_paths_in_toml(txt) if ensure_harness else txt


def write_or_update_policy(
    *,
    template_root: Path,
    target: Path,
    policy_file: Path,
    existing_cfg: dict,
    tpl_version: str,
    eff_name: str,
    write_name: bool = True,
    eff_stage: str,
    eff_lang: str,
    det_roots: list[str],
    head_sha: str,
    sync: bool,
    do_full: bool,
    ensure_harness: bool,
    is_copied_checkout: bool,
    has_existing_code: bool,
    has_specs_dir: bool,
    dry_run: bool = False,
    planned: list[tuple[str, str]] | None = None,
) -> None:
    def _commit(new_txt: str, old_txt: str | None) -> None:
        if old_txt is None:
            action = "create"
        elif old_txt == new_txt:
            return
        else:
            action = "update"
        if planned is not None:
            planned.append((action, "docs-policy.toml"))
        if not dry_run:
            policy_file.write_text(new_txt, encoding="utf-8")

    if policy_file.is_file():
        old_txt = policy_file.read_text(encoding="utf-8")
        txt = old_txt
        if do_full and not sync and not is_copied_checkout and "adoption" not in existing_cfg and "severity" not in existing_cfg:
            txt = _upgrade_minimal_policy_in_place(
                txt,
                template_root=template_root,
                existing_cfg=existing_cfg,
                eff_name=eff_name,
                write_name=write_name,
                eff_stage=eff_stage,
                eff_lang=eff_lang,
                det_roots=det_roots,
                head_sha=head_sha,
                has_existing_code=has_existing_code,
                has_specs_dir=has_specs_dir,
                ensure_harness=ensure_harness,
            )
            _commit(txt, old_txt)
            return
        txt = re.sub(r'identity\s*=\s*"template"', 'identity = "product"', txt)
        if not sync:
            if write_name:
                txt = _set_project_key(txt, "name", json.dumps(eff_name, ensure_ascii=False))
            txt = _set_project_key(txt, "default_stage", f'"{eff_stage}"')
            txt = _set_project_key(txt, "language", f'"{eff_lang}"')
            existing_anchor = str(existing_cfg.get("collaboration", {}).get("review_anchor_sha", "")).strip()
            if head_sha and (is_copied_checkout or not existing_anchor):
                txt = anchor_review_sha_in_policy(txt, head_sha)
        else:
            if re.search(r"^\s*discipline_version\s*=", txt, flags=re.MULTILINE):
                txt = re.sub(r'^\s*discipline_version\s*=\s*"[^"]*"', f'discipline_version = "{tpl_version}"', txt, flags=re.MULTILINE)
            elif re.search(r"^\s*version\s*=", txt, flags=re.MULTILINE):
                txt = re.sub(r"(^\s*version\s*=\s*[^\r\n]+\r?\n)", rf'\1discipline_version = "{tpl_version}"\n', txt, count=1, flags=re.MULTILINE)
            else:
                txt = f'discipline_version = "{tpl_version}"\n' + txt
        if (is_copied_checkout and not sync) or (re.search(r'source_roots\s*=\s*\[[^\]]*"examples(?:/[^"]*)?"', txt) and not (target / "examples").is_dir()):
            txt = re.sub(r"source_roots\s*=\s*\[[^\]]*\]", f"source_roots = {json.dumps(det_roots)}", txt, flags=re.S)
        if not sync and has_existing_code and not has_specs_dir:
            txt = re.sub(r'(\[adoption\][^\[]*?^\s*stage\s*=\s*)"adopted"', r'\1"observed"', txt, flags=re.MULTILINE | re.DOTALL)
        _commit(ensure_harness_paths_in_toml(txt) if ensure_harness else txt, old_txt)
    elif do_full:
        txt = build_full_policy(template_root, eff_name, eff_stage, eff_lang, det_roots, head_sha, has_existing_code, has_specs_dir, ensure_harness)
        _commit(txt, None)
    else:
        txt = build_minimal_policy(tpl_version, eff_name, eff_stage, eff_lang, det_roots, has_existing_code)
        _commit(ensure_harness_paths_in_toml(txt) if ensure_harness else txt, None)


def resolve_skills(
    skills_arg: str | None,
    explicit_vendor: bool,
    sync: bool,
    has_existing_code: bool,
    has_ui_files: bool,
    target: Path,
) -> tuple[str, ...] | None:
    existing_installed = [
        s for s in ALL_KNOWN_SKILLS if (target / ".agents" / "skills" / s / "SKILL.md").is_file()
    ]
    if skills_arg is not None:
        raw = skills_arg.strip()
        low = raw.lower()
        if low in ("", "none"):
            return ()
        if low == "all":
            return CORE_SKILLS
        if low == "auto":
            return tuple(s for s in CORE_SKILLS if not (s == "frontend-design-engineering" and has_existing_code and not has_ui_files))
        picked = [item.strip() for item in raw.split(",") if item.strip()]
        unknown = [s for s in picked if s not in ALL_KNOWN_SKILLS]
        if unknown:
            print(f"Unknown skill(s): {', '.join(unknown)}. Valid: {', '.join(ALL_KNOWN_SKILLS)}", file=sys.stderr)
            return None
        return tuple(dict.fromkeys(picked))
    if not explicit_vendor:
        # Without explicit --self-contained/--with-web, --sync refreshes only skills already installed.
        return tuple(existing_installed) if sync else ()
    skip_fe = has_existing_code and not has_ui_files
    if sync:
        has_fe_already = "frontend-design-engineering" in existing_installed
        base = [s for s in CORE_SKILLS if not (s == "frontend-design-engineering" and skip_fe and not has_fe_already)]
        for s in existing_installed:
            if s not in base:
                base.append(s)
        return tuple(base)
    return tuple(s for s in CORE_SKILLS if not (s == "frontend-design-engineering" and skip_fe))
