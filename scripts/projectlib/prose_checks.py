# Role: Plain-language, project-language, placeholder, and stable-spec structure checks separated from validator core.
# Out of scope: Ownership globs, AST import scanning, or file-size budget enforcement (kept in validator.py).
# Anchors: spec=graph.validator, ADR-002, ADR-003, SRC-010, SRC-013, SRC-018, SRC-019

from __future__ import annotations

import os
import re
import tomllib
from pathlib import Path
from typing import Any

from .model import ProjectGraph, normalize_doc_roots

DISCLAIMER_CHAINS = (
    "does not by itself",
    "alone does not",
    "alone is not",
    "is not proof",
    "cannot establish",
    "proves no",
    "is not a substitute",
    "不能证明",
    "并不等于",
    "不等于",
    "不能替代",
)
PLACEHOLDER_RE = re.compile(r"\{\{[^{}\n]+\}\}")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def scrub_examples(line: str) -> str:
    """Strip inline quoted/code examples before checking plain-language phrase patterns."""
    cleaned = re.sub(r"`[^`]*`|\"[^\"]*\"|'[^']*'|「[^」]*」|（[^）]*）", "", line)
    return cleaned.lower()


def strip_non_mermaid_fences(raw_md: str) -> str:
    """Strip fenced code blocks except ```mermaid diagrams so retired SRC-* citations inside diagrams stay checked."""
    def _repl(match: re.Match[str]) -> str:
        block = match.group(0)
        first_line = block.splitlines()[0].strip().lower()
        return block if first_line.startswith(("```mermaid", "~~~mermaid")) else ""

    return re.sub(r"```[\s\S]*?```|~~~[\s\S]*?~~~", _repl, raw_md)


SKIP_DOC_DIRS = {
    ".git",
    "archive",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build",
    "tmp",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
}


def collect_live_markdown_files(
    root: Path,
    extra_doc_roots: tuple[str, ...] | list[str] | None = None,
) -> list[Path]:
    """Collect active markdown files across entrypoints, docs/guides/skills/specs/templates, and optional doc_roots."""
    root_res = root.resolve()
    results: list[Path] = []
    seen: set[Path] = set()

    def _in_repo(fp: Path) -> Path | None:
        try:
            resolved = fp.resolve()
        except OSError:
            return None
        return resolved if resolved.is_relative_to(root_res) else None

    def _add(fp: Path) -> None:
        if not fp.is_file():
            return
        resolved = _in_repo(fp)
        if resolved is None or resolved in seen:
            return
        seen.add(resolved)
        results.append(root / resolved.relative_to(root_res))

    for top in (
        "AGENTS.md",
        "ARCHITECTURE.md",
        "README.md",
        "README_CN.md",
        "CONTRIBUTING.md",
        "src/README.md",
        "tests/README.md",
        "archive/README.md",
    ):
        _add(root / top)
    ex_dir = root / "examples"
    if ex_dir.is_dir():
        for ex_readme in sorted(ex_dir.glob("*/README.md")):
            _add(ex_readme)
    walk_roots: list[str] = ["docs", "templates", ".agents"]
    for clean in normalize_doc_roots(extra_doc_roots):
        if clean not in walk_roots:
            walk_roots.append(clean)
    for folder in walk_roots:
        fp = root / folder
        if _in_repo(fp) is None:
            continue
        if fp.is_file() and fp.suffix.lower() == ".md":
            _add(fp)
        elif fp.is_dir():
            for dirpath, dirnames, filenames in os.walk(fp):
                dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_DOC_DIRS and not d.startswith(".")]
                for fn in sorted(filenames):
                    if fn.lower().endswith(".md"):
                        _add(Path(dirpath) / fn)
    return results


def _check_work_toml_language(root: Path, emit: Any) -> None:
    candidates: list[Path] = [root / "docs" / "work.toml"]
    for sub in ("specs", "domains"):
        sub_dir = root / "docs" / sub
        if sub_dir.is_dir():
            candidates.extend(sorted(sub_dir.glob("*/work.toml")))
    for work_path in candidates:
        if not work_path.is_file():
            continue
        rel_work = work_path.relative_to(root).as_posix()
        try:
            data = tomllib.loads(work_path.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError):
            continue
        for ms in data.get("milestones", []):
            name = str(ms.get("name", "")).strip()
            if name and not CJK_RE.search(name):
                emit(
                    "project_language_mismatch",
                    "project_language_mismatch",
                    rel_work,
                    f'docs-policy.toml sets language = "zh", so milestone `{ms.get("id", "")}` name must be in plain Chinese.',
                    1,
                )
        for task in data.get("tasks", []):
            title = str(task.get("title", "")).strip()
            if title and not CJK_RE.search(title):
                emit(
                    "project_language_mismatch",
                    "project_language_mismatch",
                    rel_work,
                    f'docs-policy.toml sets language = "zh", so task `{task.get("id", "")}` title must be in plain Chinese.',
                    1,
                )


def check_plain_language(
    root: Path,
    md_files: list[Path],
    emit: Any,
    policy: dict[str, Any] | None = None,
) -> None:
    """Validate rule-doc disclaimer chains, unresolved placeholders, and zh language compliance."""
    proj_cfg = (policy or {}).get("project", {})
    identity = str(proj_cfg.get("identity", "product")).strip()
    proj_lang = str(proj_cfg.get("language", "")).strip().lower()

    if identity != "template" and proj_lang == "zh":
        _check_work_toml_language(root, emit)

    for fp in md_files:
        rel = fp.relative_to(root).as_posix()
        is_template = rel.startswith("templates/")
        # Hedge phrases matter in rule documents agents follow; elsewhere a negation is ordinary prose.
        is_rule_doc = rel in {"AGENTS.md", "docs/README.md"} or rel.startswith(("docs/contracts/", "docs/guides/", "templates/"))
        raw_text = fp.read_text(encoding="utf-8")
        if (
            identity != "template"
            and proj_lang == "zh"
            and not is_template
            and (rel in {"AGENTS.md", "ARCHITECTURE.md", "docs/README.md"} or rel.startswith(("docs/specs/", "docs/design/", "docs/decisions/")))
        ):
            prose = re.sub(r"\A---\s*\n.*?\n---\s*(?:\n|\Z)", "", raw_text, flags=re.S)
            prose = re.sub(r"```[\s\S]*?```|~~~[\s\S]*?~~~", "", prose).strip()
            if prose and len(CJK_RE.findall(prose)) < 6:
                emit(
                    "project_language_mismatch",
                    "project_language_mismatch",
                    rel,
                    'docs-policy.toml sets language = "zh", so project documentation must contain substantial plain Chinese prose.',
                    1,
                )
        in_fence = False
        for ln, raw_line in enumerate(raw_text.splitlines(), 1):
            st = raw_line.strip()
            if st.startswith(("```", "~~~")):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            if is_rule_doc:
                scrubbed = scrub_examples(raw_line)
                for phrase in DISCLAIMER_CHAINS:
                    if phrase in scrubbed:
                        emit(
                            "disclaimer_phrases",
                            "disclaimer_phrases",
                            rel,
                            f"`{phrase}` may start a chain of defensive hedges; if it does, state the scope directly.",
                            ln,
                        )
            if not is_template and PLACEHOLDER_RE.search(re.sub(r"`[^`]*`", "", raw_line)):
                emit("unresolved_placeholder", "broken_links_and_ids", rel, "Unresolved `{{...}}` template placeholder outside `templates/`.", ln)


def check_spec_structure(graph: ProjectGraph, emit: Any) -> None:
    """Remind on structural depth for usable/stable ARCHITECTURE.md and stable domain/module specs without failing builds."""
    if graph.is_day_zero_synthetic:
        return
    root = Path(graph.root_dir)
    if (root / "ARCHITECTURE.md").is_file() and graph.default_stage in ("usable", "stable") and not graph.system_mermaid:
        emit(
            "incomplete_spec_structure",
            "spec_structure_reminder",
            "ARCHITECTURE.md",
            "Root `ARCHITECTURE.md` at `usable`/`stable` stage should include at least one Mermaid system diagram.",
            1,
            default_sev="advisory",
        )
    for dom in graph.domains.values():
        if dom.stage != "stable" or dom.doc_path == "ARCHITECTURE.md":
            continue
        if not dom.mermaid_blocks:
            emit(
                "incomplete_spec_structure",
                "spec_structure_reminder",
                dom.doc_path,
                f"Stable domain spec `{dom.id}` should include at least one Mermaid diagram.",
                1,
                default_sev="advisory",
            )
        if len(re.findall(r"(?m)^##\s+\S", dom.body_markdown)) < 2:
            emit(
                "incomplete_spec_structure",
                "spec_structure_reminder",
                dom.doc_path,
                f"Stable domain spec `{dom.id}` should document responsibilities, boundaries, and checks across structured `##` sections.",
                1,
                default_sev="advisory",
            )
    for mod in graph.modules.values():
        if mod.stage != "stable":
            continue
        if len(re.findall(r"(?m)^##\s+\S", mod.body_markdown)) < 2:
            emit(
                "incomplete_spec_structure",
                "spec_structure_reminder",
                mod.doc_path,
                f"Stable module spec `{mod.id}` should document runtime logic, boundaries, invariants, and checks across structured `##` sections.",
                1,
                default_sev="advisory",
            )
