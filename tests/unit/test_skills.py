from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "check"))

from checks import skills  # noqa: E402


def _copy_skills(tmp_path: Path):
    copied = tmp_path / "skills"
    shutil.copytree(ROOT / ".agents" / "skills", copied)
    return copied


def test_reference_links_resolve_relative_to_the_reference(tmp_path, monkeypatch):
    copied = _copy_skills(tmp_path)
    monkeypatch.setattr(skills, "SKILLS", copied)
    skill = copied / "text-workflow"
    quality = skill / "references" / "quality.md"
    quality.write_text(
        quality.read_text(encoding="utf-8") + "\nSee [chapter](chapter.md) and [skill](../SKILL.md).\n",
        encoding="utf-8",
    )
    assert skills.problems() == []
    quality.write_text(quality.read_text(encoding="utf-8") + "\n[broken](missing.md)\n", encoding="utf-8")
    problems = skills.problems()
    assert any("SKILL-17" in item and "missing.md" in item for item in problems)


def test_resources_table_must_name_existing_resources(tmp_path, monkeypatch):
    copied = _copy_skills(tmp_path)
    monkeypatch.setattr(skills, "SKILLS", copied)
    skill = copied / "text-workflow"
    source = (skill / "SKILL.md").read_text(encoding="utf-8")
    (skill / "SKILL.md").write_text(
        source.replace("`references/quality.md`", "`references/missing.md`", 1),
        encoding="utf-8",
    )
    problems = skills.problems()
    assert any("SKILL-18 listed resource" in item and "missing.md" in item for item in problems)


def test_reference_image_links_are_checked_but_the_template_placeholder_is_allowed(tmp_path, monkeypatch):
    copied = _copy_skills(tmp_path)
    monkeypatch.setattr(skills, "SKILLS", copied)
    assert skills.problems() == []
    quality = copied / "text-workflow" / "references" / "quality.md"
    quality.write_text(
        quality.read_text(encoding="utf-8") + "\n![missing image](assets/missing.png)\n",
        encoding="utf-8",
    )
    problems = skills.problems()
    assert any("SKILL-17" in item and "assets/missing.png" in item for item in problems)
