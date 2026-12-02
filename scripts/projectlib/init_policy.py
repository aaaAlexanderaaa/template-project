# Role: Policy TOML generation/mutation, target code/UI detection, and skill selection helpers for `init_repo.py`.
# Out of scope: Copying template/script files, sanitizing template checkouts, or printing CLI summaries.
# Anchors: spec=perspective.server, ADR-002, ADR-014, SRC-049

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
    stage: str,
    lang: str,
    det_roots: list[str],
    head_sha: str,
    has_existing_code: bool,
    has_specs_dir: bool,
    do_self_contained: bool,
) -> str:
    base_policy = (template_root / "docs-policy.toml").read_text(encoding="utf-8")
    base_policy = base_policy.replace('identity = "template"', f'identity = "product"\nlanguage = "{lang}"')
    base_policy = base_policy.replace('default_stage = "stable"', f'default_stage = "{stage}"')
    base_policy = re.sub(r"source_roots\s*=\s*\[[^\]]*\]", f"source_roots = {json.dumps(det_roots)}", base_policy, flags=re.S)
    base_policy = anchor_review_sha_in_policy(base_policy, head_sha)
    if has_existing_code and not has_specs_dir:
        base_policy = re.sub(r'(\[adoption\][^\[]*?^\s*stage\s*=\s*)"adopted"', r'\1"observed"', base_policy, flags=re.MULTILINE | re.DOTALL)
    return ensure_harness_paths_in_toml(base_policy) if do_self_contained else base_policy


def resolve_skills(
    skills_arg: str | None,
    do_self_contained: bool,
    sync: bool,
    has_existing_code: bool,
    has_ui_files: bool,
    target: Path,
) -> tuple[str, ...] | None:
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
    if not do_self_contained:
        return ()
    skip_fe = has_existing_code and not has_ui_files
    if sync:
        has_fe_already = (target / ".agents" / "skills" / "frontend-design-engineering" / "SKILL.md").is_file()
        return tuple(s for s in CORE_SKILLS if not (s == "frontend-design-engineering" and skip_fe and not has_fe_already))
    return tuple(s for s in CORE_SKILLS if not (s == "frontend-design-engineering" and skip_fe))
