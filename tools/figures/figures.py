"""The figures tool: generated figure packages, dual-engine build and static checks."""

from __future__ import annotations

import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

import lib

TEMPLATE = Path(__file__).resolve().with_name("figure_template.py")
ID_RE = re.compile(r"^KNW(\d{8}T\d{6}Z)([0-9A-Z]{4})$")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
ALLOWED_SUFFIXES = {".png", ".svg", ".drawio"}
DRAWIO_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _figures_root(ctx) -> Path:
    return ctx.root / "vault" / "figures"


def _entries_root(ctx) -> Path:
    return ctx.root / "vault" / "library" / "entries"


def _lock_path(ctx) -> Path:
    return ctx.root / "tmp" / "cache" / "figures" / "figures.lock"


def _problem(where: str, code: str, message: str) -> str:
    return f"{where}: {code} {message}"


def _valid_id(value: object) -> bool:
    if not isinstance(value, str):
        return False
    match = ID_RE.fullmatch(value)
    if match is None:
        return False
    try:
        lib.suffix_value(match.group(2))
        datetime.strptime(match.group(1), "%Y%m%dT%H%M%SZ")
    except (ValueError, lib.WorkspaceError):
        return False
    return True


def _entry_ids(ctx) -> set[str]:
    entries = _entries_root(ctx)
    if not entries.is_dir():
        return set()
    return {path.stem for path in entries.glob("*.md") if _valid_id(path.stem)}


def _package_dirs(ctx) -> list[Path]:
    figures = _figures_root(ctx)
    if not figures.is_dir():
        return []
    return sorted(path for path in figures.iterdir() if path.is_dir())


def _local_targets(ctx, entry_id: str, entry_path: Path) -> tuple[list[str], list[str]]:
    """Return (valid figure filenames, FIG-4 problems) for one chapter body."""
    package = _figures_root(ctx) / entry_id
    where = f"{lib.LIBRARY_REL}/entries/{entry_id}.md"
    good: list[str] = []
    problems: list[str] = []
    try:
        text = entry_path.read_text(encoding="utf-8")
        _fields, body = lib.parse_markdown(text)
    except (OSError, UnicodeError, lib.UsageError):
        return [], []
    visible = lib.markdown_visible(body)
    for issue in lib.markdown_image_syntax_issues(body):
        problems.append(_problem(where, "FIG-4", issue))
    for match in lib.MARKDOWN_IMAGE_RE.finditer(visible):
        target = match.group(2).strip()
        name, issue = lib.figure_image_problem(entry_id, target)
        if issue:
            problems.append(_problem(where, "FIG-4", issue))
            continue
        if name is None or not (package / name).is_file():
            problems.append(_problem(where, "FIG-4", f"figure target is missing or not a file: {target}"))
            continue
        good.append(name)
    return good, problems


def _svg_problems(ctx, path: Path) -> list[str]:
    problems: list[str] = []
    where = path.relative_to(ctx.root).as_posix()
    try:
        root = ET.parse(path).getroot()
        raw = ctx.host.fs.read_text(path)
    except (OSError, ET.ParseError) as exc:
        return [_problem(where, "FIG-5", f"SVG is not parseable XML: {exc}")]
    tag = root.tag.rsplit("}", 1)[-1]
    if tag != "svg":
        problems.append(_problem(where, "FIG-5", "root element must be <svg>"))
    raster = any(
        node.tag.rsplit("}", 1)[-1].casefold() in {"image", "img", "feimage"}
        for node in root.iter()
    )
    if raster or "data:image" in raw.casefold():
        problems.append(
            _problem(where, "FIG-5", "SVG embeds a raster image or data:image payload; figure must remain vector")
        )
    return problems


def _package_problems(ctx, package: Path, entry_ids: set[str]) -> list[str]:
    problems: list[str] = []
    entry_id = package.name
    where = f"{lib.FIGURES_REL}/{entry_id}"
    if not _valid_id(entry_id):
        return [_problem(where, "FIG-2", "package directory name must be a KNW entry ID")]
    if entry_id not in entry_ids:
        problems.append(_problem(where, "FIG-2", "figure package has no live knowledge entry"))
    files: set[str] = set()
    for path in sorted(package.iterdir()):
        if path.is_dir():
            problems.append(_problem(f"{where}/{path.name}", "FIG-3", "figure packages are flat; no subdirectories"))
            continue
        files.add(path.name)
        if path.name == "figures.py":
            if path.stat().st_size == 0:
                problems.append(_problem(f"{where}/{path.name}", "FIG-3", "generator is empty"))
            continue
        if path.suffix not in ALLOWED_SUFFIXES:
            problems.append(_problem(f"{where}/{path.name}", "FIG-3", "unexpected file in figure package; allowed: figures.py, PNG, SVG, .drawio"))
            continue
        if path.stat().st_size == 0:
            problems.append(_problem(f"{where}/{path.name}", "FIG-3", "figure artifact is empty"))
        if path.suffix == ".png" and not path.read_bytes().startswith(PNG_MAGIC):
            problems.append(_problem(f"{where}/{path.name}", "FIG-3", "file does not have a PNG signature"))
        if path.suffix == ".svg":
            problems.extend(_svg_problems(ctx, path))
    if "figures.py" not in files:
        problems.append(_problem(where, "FIG-3", "figures.py generator is missing"))

    stems: set[str] = set()
    for name in files:
        path = Path(name)
        if path.suffix in (".png", ".svg", ".drawio"):
            if not DRAWIO_RE.fullmatch(path.stem):
                problems.append(_problem(f"{where}/{name}", "FIG-3", "figure stem must be lowercase-hyphenated"))
            stems.add(path.stem)
    for stem in sorted(stems):
        for suffix in (".png", ".svg"):
            if f"{stem}{suffix}" not in files:
                problems.append(_problem(f"{where}/{stem}{suffix}", "FIG-3", "figure needs both PNG and SVG outputs"))
        if f"{stem}.drawio" in files and (f"{stem}.png" not in files or f"{stem}.svg" not in files):
            problems.append(_problem(f"{where}/{stem}.drawio", "FIG-3", "draw.io source needs matching PNG and SVG exports"))
    return problems


def _record_problems(ctx, record_id: str, entry_ids: set[str]) -> list[str]:
    """Static figure problems for one record, shared by figures check and library verify."""
    figures = _figures_root(ctx)
    if figures.exists() and not figures.is_dir():
        return [_problem(lib.FIGURES_REL, "FIG-1", "figures must be a directory")]
    entry_path = _entries_root(ctx) / f"{record_id}.md"
    if not entry_path.is_file():
        return []
    problems: list[str] = []
    good, ref_problems = _local_targets(ctx, record_id, entry_path)
    problems.extend(ref_problems)
    package = figures / record_id
    if not package.exists():
        return problems
    if not package.is_dir():
        return problems + [_problem(f"{lib.FIGURES_REL}/{record_id}", "FIG-1", "figure package must be a directory")]
    problems.extend(_package_problems(ctx, package, entry_ids))
    used = set(good)
    pngs = {path.name for path in package.glob("*.png")}
    for name in sorted(pngs - used):
        problems.append(
            _problem(
                f"{package.relative_to(ctx.root).as_posix()}/{name}",
                "FIG-4",
                "figure is not referenced by its chapter",
            )
        )
    return problems


def check_record(ctx, record_id: str) -> list[str]:
    """Public read-only check for one chapter's figure package and references.

    ``library verify`` calls this through the tool registry before it records a verify event;
    the figures tool remains the owner of the figure static contract.
    """
    return _record_problems(ctx, record_id, _entry_ids(ctx))


def check(ctx) -> list[str]:
    """Static check only: no matplotlib/draw.io and no build."""
    problems: list[str] = []
    figures = _figures_root(ctx)
    if figures.exists() and not figures.is_dir():
        return [_problem(lib.FIGURES_REL, "FIG-1", "figures must be a directory")]
    if figures.is_dir():
        for path in sorted(figures.iterdir()):
            if path.is_file():
                problems.append(_problem(f"{lib.FIGURES_REL}/{path.name}", "FIG-1", "stray file at figures root; packages are directories"))
    entry_ids = _entry_ids(ctx)
    for entry_id in sorted(entry_ids):
        problems.extend(_record_problems(ctx, entry_id, entry_ids))
    for package in _package_dirs(ctx):
        if package.name not in entry_ids:
            problems.extend(_package_problems(ctx, package, entry_ids))
    return problems


def _package_ids_arg(argv: list[str]) -> str | None:
    if not argv:
        return None
    if len(argv) != 1 or not _valid_id(argv[0]):
        raise lib.UsageError("figures build: give at most one KNW entry ID")
    return argv[0]


def _new_package(ctx, record_id: str) -> int:
    if not _valid_id(record_id):
        raise lib.UsageError("figures new: argument must be a KNW entry ID")
    if not (_entries_root(ctx) / f"{record_id}.md").is_file():
        raise lib.UsageError(f"figures new: no live knowledge entry {record_id}")

    def run() -> int:
        package = _figures_root(ctx) / record_id
        if package.exists():
            raise lib.UsageError(f"figures new: package {record_id} already exists")
        if not TEMPLATE.is_file():
            raise lib.WorkspaceError("figures: figure_template.py is missing")
        ctx.host.fs.mkdir(package)
        template = TEMPLATE.read_text(encoding="utf-8")
        # Keep the scaffold bytes the generator copy always had: Path.write_text translated newlines
        # with the host convention, while the atomic text port writes LF verbatim.
        ctx.host.fs.write_text_atomic(package / "figures.py", template.replace("\n", os.linesep))
        print(f"figures: created {lib.FIGURES_REL}/{record_id}/figures.py")
        return 0

    return _locked(ctx, run)


def _locked(ctx, action):
    try:
        with ctx.host.lock.exclusive(_lock_path(ctx), timeout=5.0):
            return action()
    except lib.HostUnavailable as exc:
        raise lib.WorkspaceError(f"figures: {exc}") from exc


def cmd_new(ctx, argv: list[str]) -> int:
    if len(argv) != 1:
        raise lib.UsageError("figures new: needs exactly one KNW entry ID")
    return _new_package(ctx, argv[0])


def cmd_build(ctx, argv: list[str]) -> int:
    record_id = _package_ids_arg(argv)

    def run() -> int:
        figures = _figures_root(ctx)
        packages = [figures / record_id] if record_id else _package_dirs(ctx)
        if record_id and not (figures / record_id).is_dir():
            raise lib.UsageError(f"figures build: no package {record_id}")
        if not packages:
            print("figures: no packages")
            return 0
        failed = 0
        for package in packages:
            generator = package / "figures.py"
            if not generator.is_file():
                print(f"figures build: {package.name} (figures.py is missing)", file=sys.stderr)
                failed += 1
                continue
            env = dict(os.environ)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["PYTHONUTF8"] = "1"
            try:
                completed = subprocess.run(
                    [sys.executable, "-B", str(generator)],
                    cwd=ctx.root,
                    env=env,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=300,
                )
            except subprocess.TimeoutExpired:
                print(f"figures build: {package.name} (build timed out after 300s)", file=sys.stderr)
                failed += 1
                continue
            if completed.returncode != 0:
                detail = (completed.stderr or completed.stdout).strip()
                print(
                    f"figures build: {package.name} (build failed, exit {completed.returncode})",
                    file=sys.stderr,
                )
                if detail:
                    print(detail, file=sys.stderr)
                failed += 1
            else:
                print(f"figures: built {package.name}")
        if failed:
            print(f"figures build: {failed} package(s) failed")
            return 1
        print(f"figures build: {len(packages)} package(s) ok")
        return 0

    return _locked(ctx, run)


def cmd_list(ctx, argv: list[str]) -> int:
    if argv:
        raise lib.UsageError("figures list: takes no arguments")
    packages = _package_dirs(ctx)
    if not packages:
        print("figures: empty")
        return 0
    for package in packages:
        stems = sorted({path.stem for path in package.glob("*.png")})
        print(f"{package.name}  {', '.join(stems) if stems else '(empty)'}")
    return 0


def _cmd_check(ctx, argv: list[str]) -> int:
    if argv:
        raise lib.UsageError("figures check: takes no arguments")
    problems = check(ctx)
    for problem in problems:
        print(problem)
    if problems:
        print(f"figures check: {len(problems)} problem(s)")
        return 1
    print("figures check: 0 problem(s)")
    return 0


HANDLERS = {
    ("new",): cmd_new,
    ("build",): cmd_build,
    ("list",): cmd_list,
    ("check",): _cmd_check,
}
