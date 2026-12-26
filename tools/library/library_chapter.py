"""Machine-checkable chapter form: chapter.toml parsing and readiness checks."""

from __future__ import annotations

import re
import sys
sys.dont_write_bytecode = True
import tomllib
from pathlib import Path

import lib

CHAPTER_REL = "tools/library/chapter.toml"
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
REFERENCE_DEF_RE = re.compile(
    r"(?m)^(?:[ \t]{0,3}>[ \t]?)*[ \t]{0,3}\[(?!\^)[^\]\n]+\]:[ \t]*(?:<([^>\n]+)>|([^\s]+))"
)
HTML_ANCHOR_RE = re.compile(
    r"<a\b[^>]*?\bhref\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s>]+))",
    re.IGNORECASE,
)


def _fail(message: str) -> None:
    raise lib.UsageError(f"chapter.toml: {message}")


def load_contract(path: Path | None = None, *, root: Path | None = None) -> dict:
    """Load the chapter contract from ``path``, or from the checkout at ``root``."""
    if path is None:
        if root is not None:
            path = Path(root) / CHAPTER_REL
        else:
            # Direct helper use outside a Context (the unit contract tests): the
            # contract beside the code. Commands always pass the root.
            path = Path(__file__).resolve().parent / "chapter.toml"
    try:
        with path.open("rb") as handle:
            data = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        _fail(f"cannot read contract: {exc}")
    if data.get("schema") != 1:
        _fail("schema must be 1")
    opener = data.get("opener")
    if not isinstance(opener, dict) or not isinstance(opener.get("labels"), list) or not opener["labels"]:
        _fail("opener.labels must be a non-empty list")
    if not all(isinstance(label, str) and label.strip() for label in opener["labels"]):
        _fail("opener.labels must be non-empty strings")
    sections = data.get("sections")
    if not isinstance(sections, list) or not sections:
        _fail("sections must be a non-empty list")
    seen_numbers: set[int] = set()
    for section in sections:
        if not isinstance(section, dict):
            _fail("each section must be a table")
        number = section.get("number")
        heading = section.get("heading")
        required = section.get("required")
        if isinstance(number, bool) or not isinstance(number, int) or number < 0:
            _fail("section.number must be a non-negative integer")
        if number in seen_numbers:
            _fail(f"duplicate section number {number}")
        seen_numbers.add(number)
        if not isinstance(heading, str) or not heading.strip():
            _fail(f"section {number}: heading is required")
        if not isinstance(required, bool):
            _fail(f"section {number}: required must be true or false")
    markers = data.get("markers")
    if not isinstance(markers, dict):
        _fail("markers table is required")
    for key in ("checkpoint", "checkpoint_answer", "exercise", "exercise_answer"):
        pattern = markers.get(key)
        if not isinstance(pattern, str) or not pattern:
            _fail(f"markers.{key} is required")
        try:
            re.compile(pattern)
        except re.error as exc:
            _fail(f"markers.{key} is not a valid regex: {exc}")
    placeholders = data.get("placeholders")
    if not isinstance(placeholders, dict) or not isinstance(placeholders.get("forbidden"), list):
        _fail("placeholders.forbidden must be a list")
    if not all(isinstance(item, str) and item for item in placeholders["forbidden"]):
        _fail("placeholders.forbidden must contain non-empty strings")
    figures = data.get("figures")
    if not isinstance(figures, dict):
        _fail("figures table is required")
    minimum = figures.get("minimum")
    if isinstance(minimum, bool) or not isinstance(minimum, int) or minimum < 0:
        _fail("figures.minimum must be a non-negative integer")
    return data


def _outside_fences(lines: list[str]) -> list[tuple[int, str]]:
    """Return (index, line) for lines outside Markdown fenced code blocks."""
    result: list[tuple[int, str]] = []
    fence: str | None = None
    for index, line in enumerate(lines):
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
        result.append((index, line))
    return result


def _h2(lines: list[str]) -> list[tuple[int, str]]:
    return [(index, line[3:].strip()) for index, line in _outside_fences(lines) if line.startswith("## ")]


def _text_without_fences(lines: list[str]) -> str:
    return "\n".join(line for _, line in _outside_fences(lines))


def _plain_text(text: str) -> str:
    """Drop comments, code blocks and inline code spans before marker/image scans."""
    return lib.markdown_visible(text)


def section_heading(section: dict) -> str:
    return f"{section['number']}. {section['heading']}"


def _numbered(regex: str, text: str) -> list[int]:
    return [int(match) for match in re.findall(regex, text, flags=re.MULTILINE)]


def _duplicates(values: list[int]) -> list[int]:
    seen: set[int] = set()
    repeated: set[int] = set()
    for value in values:
        if value in seen:
            repeated.add(value)
        seen.add(value)
    return sorted(repeated)


def _italic_caption(line: str) -> bool:
    line = line.strip()
    if len(line) < 3:
        return False
    for marker in ("*", "_"):
        if line.startswith(marker * 2) or line.endswith(marker * 2):
            continue
        if line.startswith(marker) and line.endswith(marker):
            return True
    return False


def _vault_boundary(record_path: Path | None, root: Path | None) -> Path | None:
    """The vault a record belongs to: the explicit root's, or the record's ancestor."""
    if root is not None:
        return Path(root) / "vault"
    if record_path is None:
        return None
    parents = record_path.parents
    return parents[2] if len(parents) > 2 else None


def _local_target_problem(
    record_path: Path | None,
    target: str,
    kind: str,
    vault: Path | None = None,
) -> str | None:
    target = target.strip().strip("<>")
    if not target or target.startswith(("http://", "https://", "mailto:", "data:", "#")):
        return None
    raw = target.split("#", 1)[0]
    if not raw:
        return None
    if re.match(r"^[A-Za-z]:", raw) or raw.startswith(("/", "\\")) or raw.startswith("file:"):
        return f"{kind} must be a relative path inside the vault: {target}"
    if record_path is None or vault is None:
        return None
    candidate = (record_path.parent / raw).resolve()
    try:
        candidate.relative_to(vault.resolve())
    except ValueError:
        return f"{kind} escapes the vault: {target}"
    if not candidate.exists():
        return f"{kind} target is missing: {target}"
    return None


def shape_problems(body: str, contract: dict) -> tuple[list[str], dict[str, str]]:
    """Return H2/opener structural problems and a number -> section text map."""
    problems: list[str] = []
    lines = body.splitlines()
    h2 = _h2(lines)
    headings = [heading for _, heading in h2]
    expected_all = [section_heading(section) for section in contract["sections"]]
    required = [section_heading(section) for section in contract["sections"] if section["required"]]

    by_heading = {section_heading(section): section for section in contract["sections"]}
    unknown = [heading for heading in headings if heading not in by_heading]
    if unknown:
        problems.append("unexpected H2 heading(s): " + ", ".join(repr(item) for item in unknown))
    duplicates = sorted({heading for heading in headings if headings.count(heading) > 1})
    if duplicates:
        problems.append("duplicate H2 heading(s): " + ", ".join(repr(item) for item in duplicates))
    missing = [heading for heading in required if heading not in headings]
    if missing:
        problems.append("missing required H2 section(s): " + ", ".join(missing))
    actual_known = [heading for heading in headings if heading in by_heading]
    expected_order = [heading for heading in expected_all if heading in actual_known]
    if actual_known != expected_order:
        problems.append("H2 sections are not in the chapter order")

    section_text: dict[str, str] = {}
    positions = [index for index, _ in h2]
    for pos, (line_index, heading) in enumerate(h2):
        end = positions[pos + 1] if pos + 1 < len(positions) else len(lines)
        content = "\n".join(lines[line_index + 1 : end]).strip()
        section_text[heading] = content
        if heading in by_heading and not content:
            problems.append(f"section {heading!r} is empty")

    first_h2 = positions[0] if positions else len(lines)
    preface = "\n".join(lines[:first_h2])
    opener_positions: dict[str, int] = {}
    for label in contract["opener"]["labels"]:
        token = f"**{label}**"
        count = preface.count(token)
        if count == 0:
            problems.append(f"opener label {token} is missing before the first H2")
        elif count > 1:
            problems.append(f"opener label {token} appears more than once before the first H2")
        else:
            opener_positions[label] = preface.find(token)
    expected_labels = list(contract["opener"]["labels"])
    if all(label in opener_positions for label in expected_labels):
        actual_order = sorted(opener_positions, key=opener_positions.__getitem__)
        if actual_order != expected_labels:
            problems.append("opener labels are not in the required order: " + ", ".join(expected_labels))
    return problems, section_text


def _section_numbers(contract: dict) -> dict[int, str]:
    return {section["number"]: section_heading(section) for section in contract["sections"]}


def readiness_problems(
    body: str,
    contract: dict,
    record_path: Path | None = None,
    *,
    root: Path | None = None,
) -> list[str]:
    """Check the machine floor of one chapter body. Not a quality judgement."""
    problems, section_text = shape_problems(body, contract)
    vault = _vault_boundary(record_path, root)
    by_number = _section_numbers(contract)
    markers = contract["markers"]

    checkpoint_text = _plain_text("\n".join(section_text.get(by_number[n], "") for n in range(1, 7)))
    answer_text = _plain_text(section_text.get(by_number.get(7, ""), ""))
    exercise_text = _plain_text(section_text.get(by_number.get(6, ""), ""))

    checkpoints = _numbered(markers["checkpoint"], checkpoint_text)
    if not _numbered(markers["checkpoint"], _plain_text(section_text.get(by_number.get(1, ""), ""))):
        problems.append("section 1 needs at least one checkpoint marker")
    checkpoint_answers = _numbered(markers["checkpoint_answer"], answer_text)
    exercises = _numbered(markers["exercise"], exercise_text)
    exercise_answers = _numbered(markers["exercise_answer"], answer_text)

    for label, values in (
        ("checkpoint", checkpoints),
        ("checkpoint answer", checkpoint_answers),
        ("exercise", exercises),
        ("exercise answer", exercise_answers),
    ):
        repeated = _duplicates(values)
        if repeated:
            problems.append(f"{label} number(s) repeated: {', '.join(map(str, repeated))}")
    if not checkpoints:
        problems.append("no checkpoint marker found in sections 1–6")
    if not checkpoint_answers:
        problems.append("no checkpoint answer found in section 7")
    if not exercises:
        problems.append("no numbered exercise found in section 6")
    if not exercise_answers:
        problems.append("no numbered exercise answer found in section 7")
    missing_answers = sorted(set(checkpoints) - set(checkpoint_answers))
    extra_answers = sorted(set(checkpoint_answers) - set(checkpoints))
    if missing_answers:
        problems.append("checkpoint(s) without answer: " + ", ".join(map(str, missing_answers)))
    if extra_answers:
        problems.append("checkpoint answer(s) without checkpoint: " + ", ".join(map(str, extra_answers)))
    missing_exercise_answers = sorted(set(exercises) - set(exercise_answers))
    extra_exercise_answers = sorted(set(exercise_answers) - set(exercises))
    if missing_exercise_answers:
        problems.append("exercise(s) without answer: " + ", ".join(map(str, missing_exercise_answers)))
    if extra_exercise_answers:
        problems.append("exercise answer(s) without exercise: " + ", ".join(map(str, extra_exercise_answers)))

    plain_body = _plain_text(body)
    for token in contract["placeholders"]["forbidden"]:
        if token in plain_body:
            problems.append(f"placeholder {token!r} is still present")

    text = plain_body
    image_count = 0
    for match in lib.MARKDOWN_IMAGE_RE.finditer(text):
        alt, target = match.group(1).strip(), match.group(2).strip()
        if not alt:
            problems.append(f"image without alt text: {target}")
        if record_path is None:
            # The prose template is not a record yet; its placeholder counts as the shape.
            if target.strip().strip("<>").split("#", 1)[0].startswith("../../figures/"):
                image_count += 1
        else:
            _name, figure_problem = lib.figure_image_problem(record_path.stem, target)
            if figure_problem:
                problems.append(figure_problem)
            else:
                raw = target.strip().strip("<>").split("#", 1)[0]
                candidate = (record_path.parent / raw).resolve()
                if candidate.is_file():
                    image_count += 1
                else:
                    problems.append(f"image target is missing or not a file: {target}")
        target_problem = _local_target_problem(record_path, target, "image", vault)
        if target_problem:
            problems.append(target_problem)
        if target:
            # A figure is a unit: the next non-empty line after the image is its caption.
            lines = text.splitlines()
            line_index = text.count("\n", 0, match.start())
            following = next((line.strip() for line in lines[line_index + 1 :] if line.strip()), "")
            if not _italic_caption(following):
                problems.append(f"image needs an italic caption line after it: {target}")

    problems.extend(lib.markdown_image_syntax_issues(body))
    minimum_figures = contract["figures"]["minimum"]
    if image_count < minimum_figures:
        problems.append(
            f"chapter needs at least {minimum_figures} generated figure(s); found {image_count}"
        )

    for match in LINK_RE.finditer(text):
        target = match.group(1).strip()
        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_problem = _local_target_problem(record_path, target, "link", vault)
        if target_problem:
            problems.append(target_problem)
    # CommonMark reference definitions and raw HTML anchors can carry a local target
    # without matching the inline-link regex; hold them to the same vault boundary.
    for match in REFERENCE_DEF_RE.finditer(text):
        target = (match.group(1) or match.group(2) or "").strip()
        target_problem = _local_target_problem(record_path, target, "link", vault)
        if target_problem:
            problems.append(target_problem)
    for match in HTML_ANCHOR_RE.finditer(text):
        target = (match.group(1) or match.group(2) or match.group(3) or "").strip()
        target_problem = _local_target_problem(record_path, target, "link", vault)
        if target_problem:
            problems.append(target_problem)
    return problems


def chapter_md_shape(source: str) -> tuple[list[str], list[str]]:
    """Machine-parseable shape of the prose template (used by the parity fixture)."""
    body = source
    lines = body.splitlines()
    headings = [heading for _, heading in _h2(lines)]
    h2_positions = [index for index, _ in _h2(lines)]
    first_h2 = h2_positions[0] if h2_positions else len(lines)
    preface = "\n".join(lines[:first_h2])
    labels = [match.group(1) for match in re.finditer(r"\*\*([^*]+)\*\*", preface)]
    return headings, labels
