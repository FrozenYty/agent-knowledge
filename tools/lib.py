"""Shared helpers for the knowledge workspace tools.

The host port lives in ``tools/host``. This module adds the small record vocabulary
used by the library and by the kernel: the one timestamp spelling, time-ordered IDs,
and the Markdown/frontmatter subset the knowledge files use.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import secrets
import sys
sys.dont_write_bytecode = True
from datetime import datetime, timezone
from pathlib import Path

# The vault is a real content directory inside the repository. Its absolute location
# is supplied by the root-bound Context; only the stable repo-relative names live here.
VAULT_REL = "vault"
LIBRARY_REL = "vault/library"
FIGURES_REL = "vault/figures"
JOURNAL_REL = "vault/library/journal/events.tsv"
HOST_DIR = Path(__file__).resolve().parent / "host"
if str(HOST_DIR) not in sys.path:
    sys.path.insert(0, str(HOST_DIR))

import host_core as host_module  # noqa: E402  (the host port has no workspace imports)

HostUnavailable = host_module.HostUnavailable
ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
STAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$")
ID_SUFFIX_RE = re.compile(r"^[A-Z0-9]{3}\d{8}T\d{6}Z([0-9A-Z]{4})$")
INLINE_CODE_RE = re.compile(r"`+[^`\n]*`+")
MARKDOWN_IMAGE_RE = re.compile(r"(?<!\\)!\[([^\]]*)\]\(\s*(<[^>\n]+>|[^)\n]+?)\s*\)")
FIGURE_STEM_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SUFFIX_BASE = len(ALPHABET)
SUFFIX_MAX = SUFFIX_BASE**4 - 1
SUFFIX_WINDOW = 4096

# Imported code is immutable for a test process; workspace data is always read fresh.
# Keying by source content lets identical tool code serve many temporary roots while an
# edited executable still reloads. No config, manifest or record is cached here.
_CODE_CACHE: dict[tuple[str, str], object] = {}


def load_code_module(module_name: str, path: Path) -> object:
    """Load Python code by content, independent of the workspace root it came from."""
    resolved = Path(path).resolve()
    digest = hashlib.sha256(resolved.read_bytes()).hexdigest()
    key = (module_name, digest)
    cached = _CODE_CACHE.get(key)
    if cached is not None:
        sys.modules[module_name] = cached
        return cached
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise UsageError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    _CODE_CACHE[key] = module
    return module


class WorkspaceError(Exception):
    exit_code = 2


class CheckFailed(WorkspaceError):
    exit_code = 1


class UsageError(WorkspaceError):
    exit_code = 2


class Refused(WorkspaceError):
    exit_code = 3


def root_command(config: dict) -> str:
    try:
        return config["repo"]["command"]
    except KeyError as exc:  # pragma: no cover - configuration is validated upstream
        raise UsageError("config.toml: [repo].command is required") from exc


def root_version(path: Path) -> str:
    """Return the release tag stored in the given root VERSION file."""
    if not path.exists():
        raise UsageError("VERSION is missing at the repository root")
    tag = path.read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"v\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", tag):
        raise UsageError("VERSION must contain one vMAJOR.MINOR.PATCH[-prerelease] tag")
    return tag


def canonical_tool_order(metadata: dict[str, tuple[int | None, bool]]) -> list[str]:
    """Foundation tools by base_order, then other required tools, then optional tools."""
    base = sorted(
        (base_order, name)
        for name, (base_order, optional) in metadata.items()
        if base_order is not None and not optional
    )
    required = sorted(
        name for name, (base_order, optional) in metadata.items() if base_order is None and not optional
    )
    optional = sorted(name for name, (base_order, optional) in metadata.items() if optional)
    return [name for _, name in base] + required + optional


def prefix_registry(config: dict) -> dict[str, str]:
    raw = config.get("ids", {}).get("prefixes", {})
    registry: dict[str, str] = {}
    for key, value in raw.items():
        if isinstance(value, dict):
            registry.update(value)
        else:
            registry[key] = value
    return registry


def tool_prefix(config: dict, tool: str) -> str:
    """Return the one ID prefix declared for a tool under [ids.prefixes.<tool>]."""
    prefixes = config.get("ids", {}).get("prefixes", {})
    group = prefixes.get(tool) if isinstance(prefixes, dict) else None
    if not isinstance(group, dict) or len(group) != 1:
        raise UsageError(f"config.toml: [ids.prefixes.{tool}] must declare exactly one prefix")
    prefix = next(iter(group))
    if len(prefix) != 3 or not prefix.isalnum() or prefix.upper() != prefix:
        raise UsageError(f"config.toml: prefix {prefix!r} must be three uppercase letters or digits")
    return prefix


def now_stamp() -> str:
    """Plain wall-clock RFC 3339 form for standalone helpers and direct unit tests.

    Workspace commands use ``ctx.now_stamp()`` so the host clock stays explicit.
    """
    return datetime.now().astimezone().isoformat(timespec="seconds")


def now_utc() -> datetime:
    """Plain UTC clock for standalone ID helpers and direct unit tests."""
    return datetime.now(timezone.utc)


def _parse_value(value: str) -> object:
    text = value.strip()
    if text in ("", "null", "~"):
        return None
    if text.startswith("[") and not text.endswith("]"):
        raise UsageError("record: malformed inline list: missing closing bracket")
    if text.startswith("[") and text.endswith("]"):
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise UsageError(f"record: malformed inline list: {exc}") from exc
        if not isinstance(data, list) or not all(isinstance(item, str) for item in data):
            raise UsageError("record: an inline list must be a JSON array of strings")
        return data
    if len(text) >= 2 and text[0] == text[-1] == '"':
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as exc:
            raise UsageError(f"record: malformed quoted value: {exc}") from exc
        if not isinstance(parsed, str):
            raise UsageError("record: a quoted value must be a string")
        return parsed
    if len(text) >= 2 and text[0] == text[-1] == "'":
        return text[1:-1]
    return text


def parse_markdown(text: str) -> tuple[dict, str]:
    """Parse the small frontmatter subset used by knowledge files.

    Scalars, quoted strings, inline lists (JSON array syntax) and literal block
    scalars are accepted. The body is returned unchanged apart from the leading
    blank line after the closing delimiter.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise UsageError("record: frontmatter must start with ---")
    try:
        end = lines.index("---", 1)
    except ValueError as exc:
        raise UsageError("record: frontmatter has no closing ---") from exc
    fields: dict = {}
    index = 1
    while index < end:
        line = lines[index]
        if not line.strip():
            index += 1
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise UsageError(f"record: frontmatter line is not a field: {line!r}")
        key = key.strip()
        value = value.strip()
        if value in ("|", "|-", "|+", ">", ">-", ">+"):
            marker = value
            key_indent = len(line) - len(line.lstrip())
            block: list[str] = []
            index += 1
            while index < end:
                candidate = lines[index]
                if candidate.strip() and len(candidate) - len(candidate.lstrip()) <= key_indent:
                    break
                block.append(candidate)
                index += 1
            content = [part for part in block if part.strip()]
            if not content:
                value = ""
            else:
                indent = min(len(part) - len(part.lstrip()) for part in content)
                stripped = [part[indent:] if part.strip() else "" for part in block]
                if marker.startswith(">"):
                    value = " ".join(part.strip() for part in stripped if part.strip())
                else:
                    value = "\n".join(stripped).rstrip("\n")
                if not marker.endswith("-"):
                    value += "\n"
            fields[key] = value
            continue
        fields[key] = _parse_value(value)
        index += 1
    body = "\n".join(lines[end + 1 :]).lstrip("\n")
    return fields, body


def markdown_visible(text: str) -> str:
    """Return the Markdown a reader can see: no comments, code blocks or inline code.

    This is deliberately a small, deterministic normalizer for chapter image and marker
    scans, not a general Markdown parser. It removes HTML comments (including multi-line),
    fenced code, indented code lines and inline code spans. The chapter form embeds figures
    as inline images, so image-like text inside those regions is not a figure.
    """
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    if "<!--" in text:
        text = text.split("<!--", 1)[0]
    lines: list[str] = []
    fence: str | None = None
    for line in text.splitlines():
        stripped = line.lstrip(" \t")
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
        if line.startswith("\t") or line.startswith("    "):
            continue
        lines.append(line)
    return INLINE_CODE_RE.sub("", "\n".join(lines))


def markdown_image_syntax_issues(text: str) -> list[str]:
    """Describe image syntax the chapter form does not accept or cannot validate.

    Inline Markdown images are validated by the caller. Reference-style images and raw HTML
    ``<img>`` tags would otherwise bypass the figure-package rule, so they are findings.
    """
    visible = markdown_visible(text)
    residual = MARKDOWN_IMAGE_RE.sub("", visible)
    issues: list[str] = []
    if re.search(r"(?<!\\)!\[", residual):
        issues.append("unsupported image syntax: use an inline Markdown image ![alt](../../figures/<ID>/<stem>.png)")
    if re.search(r"<img\b", visible, flags=re.IGNORECASE):
        issues.append("raw HTML <img> is not allowed in a chapter; use an inline Markdown figure image")
    return issues


def figure_image_problem(entry_id: str, target: str) -> tuple[str | None, str | None]:
    """Return (filename, problem) for a chapter image target.

    A generated chapter figure is one flat PNG in the entry's own package. SVG, generators,
    nested paths, another entry's package and external URLs are not chapter image targets.
    """
    prefix = f"../../figures/{entry_id}/"
    value = target.strip().strip("<>").strip()
    raw = value.split("#", 1)[0].strip()
    if not raw or raw.startswith(("http://", "https://", "data:", "mailto:")) or not raw.startswith(prefix):
        return None, f"image must be a generated figure under {prefix}<stem>.png: {target}"
    name = raw[len(prefix) :]
    if "/" in name or "\\" in name or not name.endswith(".png"):
        return None, f"image must name one lowercase-hyphenated <stem>.png in its own package: {target}"
    if not FIGURE_STEM_RE.fullmatch(name[:-4]):
        return None, f"image stem must be lowercase-hyphenated: {target}"
    return name, None


def _render_value(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, list):
        if not all(isinstance(item, str) for item in value):
            raise UsageError("record: only lists of strings can be rendered")
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, bool):
        return "true" if value else "false"
    text = str(value)
    if "\n" in text:
        return json.dumps(text, ensure_ascii=False)
    safe = text == text.strip() and ": " not in text and " #" not in text and "\n" not in text
    if text and text[0] not in "-?:!&*#{}[],|>'\"%@`" and safe:
        return text
    return json.dumps(text, ensure_ascii=False)


def render_markdown(fields: dict, body: str) -> str:
    lines = ["---"]
    for key, value in fields.items():
        lines.append(f"{key}: {_render_value(value)}")
    lines.append("---")
    lines.append("")
    lines.append(body.rstrip() + "\n")
    return "\n".join(lines)


def first_h1(body: str) -> str | None:
    for line in body.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return None


def sections(body: str) -> dict[str, str]:
    found: dict[str, list[str]] = {}
    current: str | None = None
    for line in body.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            found[current] = []
        elif current is not None:
            found[current].append(line)
    return {key: "\n".join(lines).strip() for key, lines in found.items()}


def ids_in(entries: Path) -> set[str]:
    if not entries.exists():
        return set()
    found: set[str] = set()
    for path in entries.iterdir():
        if path.name.startswith("."):
            continue
        found.add(path.name if path.is_dir() else path.stem)
    return found


def id_timestamp(value: str) -> str | None:
    match = re.match(r"^[A-Z0-9]{3}(\d{8}T\d{6}Z)", value)
    return match.group(1) if match else None


def parse_stamp(value: str | None) -> datetime:
    """Parse one RFC 3339 timestamp; a date without an offset is not a timestamp."""
    text = str(value or "").strip()
    if not STAMP_RE.match(text):
        raise UsageError(f"time: {value!r} is not an RFC 3339 timestamp with seconds and an offset")
    normalized = text[:-1] + "+00:00" if text.endswith("Z") else text
    try:
        when = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise UsageError(f"time: {value!r} is not a valid RFC 3339 timestamp") from exc
    return when


def view_stamp(value: str | None) -> str:
    """Render a stored timestamp for a generated view: local offset, seconds."""
    try:
        when = parse_stamp(value)
    except UsageError:
        return "?"
    return when.astimezone().isoformat(timespec="seconds")


def view_id_stamp(value: str | None) -> str:
    """Render the UTC timestamp embedded in a record ID for a generated view."""
    stamp = id_timestamp(str(value or ""))
    if stamp is None:
        return "?"
    try:
        when = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return "?"
    return when.astimezone().isoformat(timespec="seconds")


def stamp_sort_key(value: str | None) -> tuple[int, datetime | str]:
    """Return a total-order key for a stored instant; invalid values sort last."""
    try:
        return (0, parse_stamp(value))
    except UsageError:
        return (1, str(value or ""))


def date_of(value: str | None) -> str | None:
    """Return the local date of a stored timestamp, or None when it is not one."""
    try:
        return parse_stamp(value).astimezone().date().isoformat()
    except UsageError:
        return None


def count_lines(pairs: list[tuple[str, int]]) -> list[str]:
    """Render generated count pairs as one Markdown line each."""
    return [f"- {label}: {count}" for label, count in pairs]


class TableMarkup(str):
    """Preformatted inline Markdown for a generated-table cell."""


def table_markup(value: str) -> TableMarkup:
    """Mark a pre-escaped inline Markdown cell (for example a link) for table_row."""
    return TableMarkup(value)


def table_cell(value: object) -> str:
    """Render one generated-table cell: one line, pipe-safe, no truncation.

    Plain text escapes backslashes before pipes, so a raw backslash next to a
    pipe stays literal instead of becoming an unescaped table delimiter.
    Preformatted Markdown cells carry their own inline escapes via table_markup.
    """
    text = " ".join(str(value).split())
    if isinstance(value, TableMarkup):
        return text.replace("|", "\\|")
    return text.replace("\\", "\\\\").replace("|", "\\|")


def table_row(*cells: object) -> str:
    """Render one generated Markdown table row from its cells."""
    return "| " + " | ".join(table_cell(cell) for cell in cells) + " |"


def id_suffix(value: str) -> str | None:
    match = ID_SUFFIX_RE.match(value)
    return match.group(1) if match else None


def suffix_value(suffix: str) -> int:
    """Decode a fixed four-character Crockford suffix to its integer order."""
    if len(suffix) != 4:
        raise UsageError(f"id: suffix {suffix!r} must be exactly four characters")
    value = 0
    for char in suffix:
        try:
            digit = ALPHABET.index(char)
        except ValueError as exc:
            raise UsageError(f"id: suffix {suffix!r} is not Crockford base32") from exc
        value = value * SUFFIX_BASE + digit
    return value


def suffix_text(value: int) -> str:
    """Encode an integer as a fixed four-character Crockford suffix."""
    if not 0 <= value <= SUFFIX_MAX:
        raise UsageError(f"id: suffix value {value} is out of range")
    digits: list[str] = []
    for _ in range(4):
        digits.append(ALPHABET[value % SUFFIX_BASE])
        value //= SUFFIX_BASE
    return "".join(reversed(digits))


class IdAllocator:
    """Allocate IDs for one directory in one process, reserving candidates before their files exist."""

    def __init__(self, entries: Path):
        self.entries = entries
        self.reserved: set[str] = set()

    def next(self, prefix: str, length: int) -> str:
        return new_id(prefix, length, self.entries, reserved=self.reserved)


def new_id(
    prefix: str,
    length: int,
    entries: Path,
    reserved: set[str] | None = None,
    *,
    now: datetime | None = None,
    randbelow=None,
) -> str:
    if len(prefix) != length:
        raise UsageError(f"id: prefix {prefix!r} is not {length} characters")
    existing = ids_in(entries)
    pending = set(reserved or ())
    stamps = [stamp for value in existing | pending if (stamp := id_timestamp(value))]
    stamp = (now or now_utc()).strftime("%Y%m%dT%H%M%SZ")
    if stamps and stamp < max(stamps):
        stamp = max(stamps)
    used = [
        suffix_value(suffix)
        for value in existing | pending
        if id_timestamp(value) == stamp and (suffix := id_suffix(value)) is not None
    ]
    high = max(used, default=-1)
    low = high + 1
    if low > SUFFIX_MAX:
        raise WorkspaceError("id: the four-character suffix space is exhausted for this second; retry in the next second")
    cap = min(low + SUFFIX_WINDOW - 1, SUFFIX_MAX)
    value = low + (randbelow or secrets.randbelow)(cap - low + 1)
    candidate = f"{prefix}{stamp}{suffix_text(value)}"
    if candidate in existing or candidate in pending:
        raise WorkspaceError("id: allocated a duplicate candidate; retry")
    if reserved is not None:
        reserved.add(candidate)
    return candidate


def is_english(text: str) -> bool:
    return CJK.search(text) is None


def emit(value: object) -> None:
    json.dump(value, sys.stdout, ensure_ascii=False, indent=2, sort_keys=False)
    sys.stdout.write("\n")
