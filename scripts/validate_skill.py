#!/usr/bin/env python3
"""Validate the UKIS package structure, metadata, local links, and Python syntax.

This checks packaging integrity only. It does not execute the skill, verify the
truth of explanations, or prove compatibility with any agent platform.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FRONTMATTER_RE = re.compile(r"\A---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|$)", re.DOTALL)
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")
NAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
FIELD_RE = re.compile(r"^([A-Za-z][A-Za-z0-9_-]*):\s*(.*?)\s*$")

REQUIRED_FILES = (
    "SKILL.md",
    "README.md",
    "LICENSE",
    "SECURITY.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "CHANGELOG.md",
    "references/explanation-framework.md",
    "references/domain-playbooks.md",
    "references/research-and-evidence.md",
    "references/safety-and-boundaries.md",
    "references/quality-bar.md",
    "templates/explanation-brief.md",
    "templates/learning-plan.md",
    "templates/study-notes.md",
    "templates/research-brief.md",
    "templates/understanding-check.md",
    "scripts/ukis.py",
    "scripts/validate_skill.py",
    "tests/__init__.py",
    ".github/workflows/ci.yml",
    ".github/workflows/codeql.yml",
    ".github/workflows/macos.yml",
    ".github/dependabot.yml",
)

RESOURCE_DIRS = ("references", "templates")

TOP_LEVEL_PERMISSIONS_RE = re.compile(r"^permissions:\s*(?:\{\s*\}|read-all)?\s*(?:#.*)?$")
USES_RE = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)", re.MULTILINE)
SHA_PIN_RE = re.compile(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/[^@]+)?@[0-9a-f]{40}")


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, list[str]]:
    """Parse simple top-level key/value frontmatter; return (fields, problems)."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None, ["SKILL.md: missing YAML frontmatter block"]
    fields: dict[str, str] = {}
    problems: list[str] = []
    for line in match.group(1).splitlines():
        if not line.strip() or line[:1].isspace() or line.lstrip().startswith("#"):
            continue
        field = FIELD_RE.match(line)
        if not field:
            problems.append(f"SKILL.md: unsupported frontmatter line: {line!r}")
            continue
        key = field.group(1)
        value = field.group(2).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key in fields:
            problems.append(f"SKILL.md: duplicate frontmatter field '{key}'")
        fields[key] = value
    return fields, problems


def local_links(text: str) -> list[str]:
    """Return local-link targets from Markdown text, skipping URLs, anchors, and code."""
    without_fences = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    without_code = re.sub(r"`[^`\n]*`", "", without_fences)
    links: list[str] = []
    for raw in LINK_RE.findall(without_code):
        target = raw.strip()
        if target.startswith("<") and ">" in target:
            target = target[1 : target.index(">")]
        else:
            target = target.split()[0] if target.split() else ""
        if not target or re.match(r"^(?:[a-z][a-z0-9+.-]*:|//|#)", target, re.I):
            continue
        path_part = target.split("#", 1)[0].split("?", 1)[0]
        if path_part:
            links.append(path_part)
    return links


def validate(root: Path) -> list[str]:
    """Return a list of structural problems; an empty list means pass."""
    root = root.resolve()
    problems: list[str] = []
    if not root.is_dir():
        return [f"not a directory: {root}"]

    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            problems.append(f"missing required file: {relative}")

    skill_path = root / "SKILL.md"
    if not skill_path.is_file():
        return problems

    skill_text = skill_path.read_text(encoding="utf-8")
    fields, frontmatter_problems = parse_frontmatter(skill_text)
    problems.extend(frontmatter_problems)

    if fields is not None:
        for required in ("name", "description"):
            if not fields.get(required, "").strip():
                problems.append(f"SKILL.md: missing required frontmatter field '{required}'")
        name = fields.get("name", "")
        if name and (len(name) > 64 or not NAME_RE.fullmatch(name)):
            problems.append("SKILL.md: name must be lowercase hyphenated text, at most 64 characters")
        description = fields.get("description", "")
        if len(description) > 1024:
            problems.append("SKILL.md: description exceeds 1024 characters")

    markdown_files = sorted(root.rglob("*.md"))
    for markdown in markdown_files:
        if any(part.startswith(".") for part in markdown.relative_to(root).parts):
            continue
        relative_md = markdown.relative_to(root).as_posix()
        try:
            text = markdown.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            problems.append(f"{relative_md}: not valid UTF-8")
            continue
        for target in local_links(text):
            resolved = (markdown.parent / target).resolve()
            try:
                resolved.relative_to(root)
            except ValueError:
                problems.append(f"{relative_md}: link escapes package: {target}")
                continue
            if not resolved.exists():
                problems.append(f"{relative_md}: broken local link: {target}")

    if fields is not None:
        for directory in RESOURCE_DIRS:
            folder = root / directory
            if not folder.is_dir():
                continue
            for resource in sorted(folder.glob("*.md")):
                relative = resource.relative_to(root).as_posix()
                if relative not in skill_text:
                    problems.append(f"SKILL.md: resource is not routed from SKILL.md: {relative}")

    for py_dir in ("scripts", "tests"):
        folder = root / py_dir
        if not folder.is_dir():
            continue
        for script in sorted(folder.rglob("*.py")):
            relative = script.relative_to(root).as_posix()
            try:
                compile(script.read_text(encoding="utf-8"), str(script), "exec")
            except UnicodeDecodeError:
                problems.append(f"{relative}: not valid UTF-8")
            except SyntaxError as exc:
                problems.append(f"{relative}: Python syntax error at line {exc.lineno}: {exc.msg}")

    workflows = root / ".github" / "workflows"
    if workflows.is_dir():
        for workflow in sorted(list(workflows.glob("*.yml")) + list(workflows.glob("*.yaml"))):
            relative = workflow.relative_to(root).as_posix()
            try:
                text = workflow.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                problems.append(f"{relative}: not valid UTF-8")
                continue
            lines = text.splitlines()
            has_top_level_permissions = False
            for index, line in enumerate(lines):
                if TOP_LEVEL_PERMISSIONS_RE.match(line):
                    has_top_level_permissions = True
                    if re.match(r"^permissions:\s*(?:#.*)?$", line):
                        for subline in lines[index + 1 :]:
                            stripped = subline.strip()
                            if not stripped or stripped.startswith("#"):
                                continue
                            if not subline[:1].isspace():
                                break
                            without_comment = subline.split("#", 1)[0]
                            if re.search(r":\s*write\b", without_comment):
                                problems.append(
                                    f"{relative}: top-level permissions must not grant write access ({stripped})"
                                )
            if not has_top_level_permissions:
                problems.append(f"{relative}: missing top-level permissions block")
            if "write-all" in text:
                problems.append(f"{relative}: uses write-all permissions")
            for raw_action in USES_RE.findall(text):
                action = raw_action.strip("'\"")
                if action.startswith("./"):
                    continue
                if not SHA_PIN_RE.fullmatch(action):
                    problems.append(f"{relative}: action is not pinned to a full commit SHA: {action}")

    return problems


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except (AttributeError, ValueError, OSError):
                pass

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "skill_path",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="path to the UKIS package directory (default: repository root)",
    )
    args = parser.parse_args(argv)
    root = args.skill_path.resolve()

    if not root.is_dir():
        print(f"ERROR: not a directory: {root}", file=sys.stderr)
        return 2

    problems = validate(root)
    if problems:
        for problem in problems:
            print(f"ERROR: {problem}")
        print(f"FAILED: {len(problems)} problem(s)")
        return 1

    checked = len(REQUIRED_FILES)
    print(f"PASS: UKIS package structure, metadata, local links, Python syntax, and workflow pins checked in {root}")
    print(f"Checked {checked} required files and all Markdown links.")
    print("NOTE: this does not execute the skill, verify factual accuracy, or prove platform compatibility.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
