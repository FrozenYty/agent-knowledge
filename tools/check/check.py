"""The check tool: aggregate tool checks and repository contracts."""

from __future__ import annotations

import sys
sys.dont_write_bytecode = True
from pathlib import Path

CHECK_DIR = Path(__file__).resolve().parent
if str(CHECK_DIR) not in sys.path:
    sys.path.insert(0, str(CHECK_DIR))

import lib  # noqa: E402
from checks import architecture, cache, docs, links, skills  # noqa: E402


def run(ctx, argv: list[str]) -> int:
    if argv:
        raise lib.UsageError("check: takes no arguments")
    problems = list(ctx.check_all())
    problems.extend(architecture.problems(ctx))
    problems.extend(docs.problems(ctx))
    problems.extend(cache.problems(ctx))
    problems.extend(links.problems(ctx))
    problems.extend(skills.problems(ctx))
    for problem in problems:
        print(problem)
    if problems:
        print(f"check: {len(problems)} problem(s)")
        return 1
    print("check: 0 problem(s)")
    return 0


HANDLERS = {(): run}
