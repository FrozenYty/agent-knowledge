from __future__ import annotations

import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "check"))

from checks import skills  # noqa: E402


def _skill_root(tmp_path: Path) -> Path:
    root = tmp_path / "workspace"
    copied = root / ".agents" / "skills"
    shutil.copytree(ROOT / ".agents" / "skills", copied)
    return root


def test_reference_links_resolve_relative_to_the_reference(tmp_path):
    root = _skill_root(tmp_path)
    skill = root / ".agents" / "skills" / "text-workflow"
    quality = skill / "references" / "quality.md"
    quality.write_text(
        quality.read_text(encoding="utf-8") + "\nSee [chapter](chapter.md) and [skill](../SKILL.md).\n",
        encoding="utf-8",
    )
    assert skills.problems(SimpleNamespace(root=root)) == []
    quality.write_text(quality.read_text(encoding="utf-8") + "\n[broken](missing.md)\n", encoding="utf-8")
    problems = skills.problems(SimpleNamespace(root=root))
    assert any("SKILL-17" in item and "missing.md" in item for item in problems)


def test_resources_table_must_name_existing_resources(tmp_path):
    root = _skill_root(tmp_path)
    skill = root / ".agents" / "skills" / "text-workflow"
    source = (skill / "SKILL.md").read_text(encoding="utf-8")
    (skill / "SKILL.md").write_text(
        source.replace("`references/quality.md`", "`references/missing.md`", 1),
        encoding="utf-8",
    )
    problems = skills.problems(SimpleNamespace(root=root))
    assert any("SKILL-18 listed resource" in item and "missing.md" in item for item in problems)


def test_reference_image_links_are_checked_but_the_template_placeholder_is_allowed(tmp_path):
    root = _skill_root(tmp_path)
    assert skills.problems(SimpleNamespace(root=root)) == []
    quality = root / ".agents" / "skills" / "text-workflow" / "references" / "quality.md"
    quality.write_text(
        quality.read_text(encoding="utf-8") + "\n![missing image](assets/missing.png)\n",
        encoding="utf-8",
    )
    problems = skills.problems(SimpleNamespace(root=root))
    assert any("SKILL-17" in item and "assets/missing.png" in item for item in problems)
