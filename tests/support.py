"""Shared fixture support for a temporary knowledge-workspace copy."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _ignore(directory: str, names: list[str]) -> set[str]:
    ignored = {
        name
        for name in names
        if name in {".git", "__pycache__", ".pytest_cache", ".obsidian", ".trash"}
    }
    if Path(directory) == ROOT:
        ignored.add("tmp")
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


def run_ws(
    root: Path,
    *args: str,
    session: str | None = None,
    env: dict[str, str] | None = None,
) -> Result:
    """Run the CLI in a copied checkout. ``session`` is accepted for test compatibility."""
    child_env = dict(os.environ)
    child_env.update({"PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"})
    if env:
        child_env.update(env)
    completed = subprocess.run(
        [sys.executable, "-B", "tools/tools.py", *args],
        cwd=root,
        env=child_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    return Result(tuple(args), completed.returncode, completed.stdout, completed.stderr)
