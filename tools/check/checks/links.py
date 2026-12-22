"""Relative-link contract for authored Markdown pages."""

from __future__ import annotations

import re
from pathlib import Path

import lib

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
INLINE_CODE = re.compile(r"`+[^`\n]*`+")


def _authored_markdown(text: str) -> str:
    """Drop fenced blocks and inline code; their brackets are examples, not links."""
    lines: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        stripped = line.lstrip()
        if fence is not None:
            if stripped.startswith(fence):
                fence = None
            continue
        if stripped.startswith("```"):
            fence = "```"
            continue
        if stripped.startswith("~~~"):
            fence = "~~~"
            continue
        lines.append(line)
    return INLINE_CODE.sub("", "\n".join(lines))


def _pages() -> list[Path]:
    pages = [lib.ROOT / "README.md", lib.ROOT / "AGENTS.md"]
    pages.extend(sorted((lib.ROOT / "docs").rglob("*.md")))
    pages.extend(sorted((lib.ROOT / "tools").rglob("README.md")))
    return [page for page in pages if page.exists()]


def _link_problems(page: Path) -> list[str]:
    problems: list[str] = []
    where = page.relative_to(lib.ROOT).as_posix()
    text = _authored_markdown(page.read_text(encoding="utf-8", errors="replace"))
    for target in LINK.findall(text):
        target = target.strip().strip("<>")
        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        raw = target.split("#", 1)[0]
        if not raw:
            continue
        if raw.startswith(("/", "\\")):
            problems.append(f"{where}: LINK-1 absolute link {target!r}")
            continue
        candidate = (page.parent / raw).resolve()
        try:
            candidate.relative_to(lib.ROOT.resolve())
        except ValueError:
            problems.append(f"{where}: LINK-1 link escapes the repository: {target}")
            continue
        if not candidate.exists():
            problems.append(f"{where}: LINK-2 link target is missing: {target}")
    return problems


def problems() -> list[str]:
    found: list[str] = []
    for page in _pages():
        found.extend(_link_problems(page))
    return found
