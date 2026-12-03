# Role: Markdown rule span resolution for `read_rules.py` with external-repo template fallback.
# Out of scope: Git telemetry, AST code import scanning, or web server rendering.
# Anchors: spec=graph.model, ADR-002, ADR-014, SRC-015, SRC-049

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote, urlsplit


class RuleError(ValueError):
    """A declared reading boundary cannot be resolved safely."""


MARKER = re.compile(r"^<!-- (/?)required-reading: ([a-z][a-z0-9-]*) -->\s*$")
HEADING = re.compile(r"^#{1,6} (.+?)\s*#*\s*$")


def heading_slug(value: str) -> str:
    cleaned = re.sub(r"[^\w\s-]", "", value.strip().lower())
    return re.sub(r"\s", "-", cleaned)


def parse_frontmatter_text(text: str) -> tuple[dict[str, str], str | None]:
    opening = re.match(r"---\r?\n", text)
    if opening is None:
        return {}, "missing frontmatter"
    remaining = text[opening.end() :]
    closing = re.search(r"(?m)^---\r?\n", remaining)
    if closing is None:
        return {}, "unterminated frontmatter"
    metadata: dict[str, str] = {}
    for line in remaining[: closing.start()].splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("- "):
            continue
        if ":" not in stripped:
            return metadata, f"invalid frontmatter line: {stripped}"
        key, value = stripped.split(":", 1)
        metadata[key.strip()] = value.strip().strip("\"'")
    return metadata, None


def visible_lines(lines: list[str]) -> tuple[bool, ...]:
    fence = None
    visible = []
    for line in lines:
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line.rstrip("\r\n"))
        if fence:
            visible.append(False)
            if match and match[1][0] == fence[0] and len(match[1]) >= fence[1] and not match[2].strip():
                fence = None
        elif match:
            visible.append(False)
            fence = (match[1][0], len(match[1]))
        else:
            visible.append(True)
    if fence:
        raise RuleError("unclosed fenced block")
    return tuple(visible)


@dataclass(frozen=True)
class Unit:
    path: str
    identifier: str
    heading: str
    authority: str
    status: str
    data: bytes

    @property
    def identity(self) -> str:
        return f"{self.path}#{self.identifier}" if self.identifier != "document" else self.path


class RuleRepository:
    """Resolves `<!-- required-reading: slug -->` spans across contracts and docs."""

    CONCERN_MAP = {
        "governance": (
            "docs/contracts/collaboration-and-governance.md#governance-boundary",
            "docs/contracts/collaboration-and-governance.md#three-perspectives",
            "docs/contracts/collaboration-and-governance.md#inquiry-and-fallback",
            "docs/contracts/collaboration-and-governance.md#expectations-and-resolutions",
        ),
        "lineage": (
            "docs/contracts/collaboration-and-governance.md#governance-boundary",
            "docs/contracts/collaboration-and-governance.md#inquiry-and-fallback",
            "docs/contracts/collaboration-and-governance.md#three-level-bidirectional-lineage",
            "docs/contracts/collaboration-and-governance.md#expectations-and-resolutions",
        ),
        "architecture": (
            "docs/contracts/architecture-and-modularity.md#decomposition-and-ownership",
            "docs/contracts/architecture-and-modularity.md#anti-monolith",
        ),
        "state": ("docs/contracts/architecture-and-modularity.md#single-source-of-state",),
        "css": ("docs/contracts/architecture-and-modularity.md#css-modularity",),
        "verification": (
            "docs/contracts/delivery-and-verification.md#stage-rigor",
            "docs/contracts/delivery-and-verification.md#bidirectional-verification",
            "docs/contracts/delivery-and-verification.md#environment-aware-review",
            "docs/contracts/delivery-and-verification.md#discipline-and-transfer-verification",
            "docs/contracts/delivery-and-verification.md#data-metric-provenance",
            "docs/guides/grill.md#behavioral-discipline-evaluation-scenarios",
        ),
        "stage": ("docs/contracts/delivery-and-verification.md#stage-rigor",),
        "review": (
            "docs/contracts/delivery-and-verification.md#environment-aware-review",
            "docs/contracts/delivery-and-verification.md#independent-review-definition",
        ),
        "frontend": (
            "docs/contracts/frontend-and-visual-discipline.md#frontend-layers",
            "docs/contracts/frontend-and-visual-discipline.md#frontend-design-principles",
            "docs/contracts/frontend-and-visual-discipline.md#frontend-engineering-baseline",
            "docs/contracts/frontend-and-visual-discipline.md#reference-practices",
            "docs/contracts/frontend-and-visual-discipline.md#pre-delivery-ui-self-check",
        ),
        "information": (
            "docs/contracts/information-organization.md#reader-task-first",
            "docs/contracts/information-organization.md#organizing-schemes",
            "docs/contracts/information-organization.md#layering-and-disclosure",
            "docs/contracts/information-organization.md#form-follows-content",
            "docs/contracts/information-organization.md#document-types",
            "docs/contracts/information-organization.md#coverage-scope-freshness",
            "docs/contracts/information-organization.md#information-self-check",
        ),
        "onboarding": (
            "docs/contracts/adoption-and-synchronization.md#read-before-judgment",
            "docs/contracts/adoption-and-synchronization.md#existing-directory-safety",
            "docs/contracts/adoption-and-synchronization.md#incremental-version-sync",
        ),
        "language": ("docs/README.md#language-standard",),
        "general": (),
    }

    def __init__(self, root: Path, fallback_root: Path | None = None):
        self.root = root.resolve()
        self.fallback_root = fallback_root.resolve() if fallback_root else None
        self.units: dict[str, Unit] = {}
        self._scan(self.root, overwrite=True)
        if self.fallback_root and self.fallback_root != self.root:
            self._scan(self.fallback_root, overwrite=False)

    def _scan(self, base: Path, *, overwrite: bool) -> None:
        candidates = [
            base / "AGENTS.md",
            base / "ARCHITECTURE.md",
            base / "docs" / "README.md",
        ]
        for folder in ("contracts", "guides"):
            sub = base / "docs" / folder
            if sub.is_dir():
                candidates.extend(sorted(sub.glob("*.md")))

        for file_path in candidates:
            if not file_path.is_file():
                continue
            rel = file_path.relative_to(base).as_posix()
            target_has_doc = (not overwrite) and (rel in self.units)
            # Never bleed template-project headings/sections into a target repo's own files;
            # only allow backfilling missing required-reading spans for a custom docs/README.md.
            if target_has_doc and rel != "docs/README.md":
                continue
            raw_bytes = file_path.read_bytes()
            text = raw_bytes.decode("utf-8")
            meta, _ = parse_frontmatter_text(text)
            authority = meta.get("authority", "normative")
            status = meta.get("status", "current")

            if overwrite or rel not in self.units:
                self.units[rel] = Unit(
                    path=rel,
                    identifier="document",
                    heading=file_path.stem,
                    authority=authority,
                    status=status,
                    data=raw_bytes,
                )

            lines = text.splitlines(keepends=True)
            vis = visible_lines(lines)
            open_span: tuple[str, int] | None = None
            for idx, (line, is_vis) in enumerate(zip(lines, vis)):
                if not is_vis:
                    continue
                m = MARKER.match(line.rstrip("\r\n"))
                if not m:
                    continue
                closing, slug = m.group(1), m.group(2)
                if not closing:
                    if open_span:
                        raise RuleError(f"unclosed required-reading marker '{open_span[0]}' in {rel}:{open_span[1]}")
                    open_span = (slug, idx + 1)
                elif open_span and open_span[0] == slug:
                    body_lines = lines[open_span[1] : idx]
                    h_title = slug
                    for bl in body_lines:
                        hm = HEADING.match(bl.rstrip("\r\n"))
                        if hm:
                            h_title = hm.group(1)
                            break
                    key = f"{rel}#{slug}"
                    if overwrite or key not in self.units:
                        self.units[key] = Unit(
                            path=rel,
                            identifier=slug,
                            heading=h_title,
                            authority=authority,
                            status=status,
                            data="".join(body_lines).encode("utf-8"),
                        )
                    open_span = None
            if open_span:
                raise RuleError(f"unclosed required-reading marker '{open_span[0]}' in {rel}:{open_span[1]}")
            if target_has_doc:
                continue

            for idx, (line, is_vis) in enumerate(zip(lines, vis)):
                if not is_vis:
                    continue
                hm = HEADING.match(line.rstrip("\r\n"))
                if not hm:
                    continue
                level = line.index(" ")
                h_title = hm.group(1).strip()
                slug = heading_slug(h_title)
                key = f"{rel}#{slug}"
                if not slug or key in self.units:
                    continue
                end_idx = len(lines)
                for j in range(idx + 1, len(lines)):
                    if not vis[j]:
                        continue
                    jm = HEADING.match(lines[j].rstrip("\r\n"))
                    if jm and lines[j].index(" ") <= level:
                        end_idx = j
                        break
                self.units[key] = Unit(
                    path=rel,
                    identifier=slug,
                    heading=h_title,
                    authority=authority,
                    status=status,
                    data="".join(lines[idx:end_idx]).encode("utf-8"),
                )

    def routes(self) -> dict[str, object]:
        return {
            "concerns": {k: list(v) for k, v in sorted(self.CONCERN_MAP.items())},
            "units": sorted(self.units.keys()),
        }

    def resolve_ref(self, ref: str) -> Unit:
        parsed = urlsplit(unquote(ref.strip()))
        if parsed.fragment:
            key = f"{parsed.path}#{parsed.fragment.lower()}"
            if key in self.units:
                return self.units[key]
            exact_key = f"{parsed.path}#{parsed.fragment}"
            if exact_key in self.units:
                return self.units[exact_key]
            raise RuleError(f"Unknown fragment #{parsed.fragment} in {parsed.path}")
        if parsed.path in self.units:
            return self.units[parsed.path]
        raise RuleError(f"unknown rule unit: {ref}")

    def prepare(self, concerns: list[str], targets: list[str], includes: list[str]) -> list[Unit]:
        selected: list[Unit] = []
        seen: set[str] = set()
        refs: list[str] = ["AGENTS.md"]
        for opt_ref in ("docs/README.md#task-context", "docs/README.md#language-standard"):
            if opt_ref in self.units:
                refs.append(opt_ref)
        for c in concerns:
            if c not in self.CONCERN_MAP:
                raise RuleError(f"unknown concern '{c}'; run `read_rules.py list`")
            for item in self.CONCERN_MAP[c]:
                if item.startswith("docs/README.md#") and item not in self.units:
                    continue
                refs.append(item)
        refs.extend(targets)
        refs.extend(includes)
        for ref in refs:
            unit = self.resolve_ref(ref)
            if unit.identity not in seen:
                seen.add(unit.identity)
                selected.append(unit)
        return selected

    def transcript(self, units: list[Unit]) -> str:
        manifest = {
            "version": 2,
            "unit_count": len(units),
            "units": [{"identity": u.identity, "bytes": len(u.data)} for u in units],
        }
        chunks = [json.dumps(manifest, ensure_ascii=False, indent=2), ""]
        for u in units:
            chunks.append(f"=== UNIT {u.identity} ===")
            chunks.append(u.data.decode("utf-8").rstrip())
            chunks.append(f"=== END {u.identity} ===\n")
        return "\n".join(chunks)
