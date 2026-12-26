"""Shared fixture support for a temporary knowledge-workspace copy."""

from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import kernel  # noqa: E402  (path is prepared above)


def _ignore(directory: str, names: list[str]) -> set[str]:
    ignored = {
        name
        for name in names
        if name in {".git", "__pycache__", ".pytest_cache", ".obsidian", ".trash"}
    }
    if Path(directory) == ROOT:
        # Documentation links into tests/README.md, so the fixture keeps the suite;
        # CI metadata is not part of the workspace contract.
        ignored.update({"tmp", ".github"})
    return ignored


IGNORE = _ignore


@dataclass(frozen=True)
class Result:
    args: tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0


def copy_workspace(destination: Path) -> Path:
    target = destination / "workspace"
    shutil.copytree(ROOT, target, ignore=IGNORE)
    normalize_reference(target)
    return target


def normalize_reference(root: Path) -> None:
    """Reset instance-owned knowledge data so reference tests see an empty vault."""
    for relative in (
        "vault/library/entries",
        "vault/library/journal",
        "vault/library/catalog",
        "vault/figures",
    ):
        target = root / relative
        if target.is_dir():
            shutil.rmtree(target)
    rebuilt = run_ws(root, "library", "index")
    if not rebuilt.ok:
        raise AssertionError(f"fixture: library index failed: {rebuilt.stderr}")


class ReferenceWorkspace:
    """A normalized baseline plus an in-place reset between tests.

    Each pytest worker owns one baseline; the fixture restores its exact bytes and removes
    files/directories added by a test before and after every use. ``tmp_path`` remains
    per-test, and xdist workers have separate roots.
    """

    def __init__(self, root: Path):
        self.root = root
        self._dirs: set[Path] = set()
        self._files: dict[Path, bytes] = {}
        for path in sorted(root.rglob("*")):
            relative = path.relative_to(root)
            if path.is_symlink():
                continue
            if path.is_dir():
                self._dirs.add(relative)
            elif path.is_file():
                self._files[relative] = path.read_bytes()

    def _clear_tree(self) -> None:
        for path in sorted(self.root.rglob("*"), key=lambda item: len(item.parts), reverse=True):
            relative = path.relative_to(self.root)
            try:
                if path.is_symlink() or path.is_file():
                    if relative not in self._files:
                        try:
                            path.chmod(0o600)
                        except OSError:
                            pass
                        path.unlink()
                elif path.is_dir() and relative not in self._dirs:
                    path.rmdir()
            except OSError:
                # A later pass still has a chance after its children are handled.
                pass

    def reset(self) -> None:
        self._clear_tree()
        for relative in sorted(self._dirs, key=lambda item: len(item.parts)):
            (self.root / relative).mkdir(parents=True, exist_ok=True)
        for relative, expected in self._files.items():
            target = self.root / relative
            try:
                current = target.read_bytes()
            except OSError:
                current = None
            if current != expected:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(expected)


def run_ws(
    root: Path,
    *args: str,
    session: str | None = None,
    env: dict[str, str] | None = None,
    real_cli: bool = False,
    cwd: Path | None = None,
) -> Result:
    """Run the knowledge kernel in-process by default; ``real_cli`` uses the true entry."""
    child_env = dict(os.environ)
    child_env.update({"PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"})
    if env:
        child_env.update(env)
    if not real_cli:
        out = io.StringIO()
        err = io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            returncode = kernel.Kernel(root).run(list(args))
        return Result(tuple(args), returncode, out.getvalue(), err.getvalue())
    entry = Path(root).resolve() / "tools" / "tools.py"
    completed = subprocess.run(
        [sys.executable, "-B", str(entry), *args],
        cwd=str(Path(cwd).resolve() if cwd is not None else Path(root).resolve()),
        env=child_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    return Result(tuple(args), completed.returncode, completed.stdout, completed.stderr)
