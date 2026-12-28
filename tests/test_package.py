"""Structural validation tests for the UKIS package."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import validate_skill  # noqa: E402


def copy_package(destination: Path) -> Path:
    target = destination / "ukis"
    shutil.copytree(
        ROOT,
        target,
        ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"),
    )
    return target


class RepositoryValidationTests(unittest.TestCase):
    def test_repository_package_is_clean(self) -> None:
        self.assertEqual(validate_skill.validate(ROOT), [])

    def test_validator_cli_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "validate_skill.py"), str(ROOT)],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS: UKIS package", result.stdout)

    def test_skill_frontmatter_is_valid(self) -> None:
        fields, problems = validate_skill.parse_frontmatter((ROOT / "SKILL.md").read_text(encoding="utf-8"))
        self.assertEqual(problems, [])
        self.assertIsNotNone(fields)
        assert fields is not None
        self.assertEqual(fields["name"], "universal-knowledge-intelligence-system")
        self.assertIn("UKIS", fields["description"])
        self.assertLessEqual(len(fields["name"]), 64)
        self.assertLessEqual(len(fields["description"]), 1024)


class ValidatorFailureTests(unittest.TestCase):
    def test_missing_directory_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            problems = validate_skill.validate(Path(tmp) / "not-here")
            self.assertTrue(any("not a directory" in problem for problem in problems))

    def test_empty_directory_reports_missing_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            problems = validate_skill.validate(Path(tmp))
            self.assertIn("missing required file: SKILL.md", problems)
            self.assertIn("missing required file: references/explanation-framework.md", problems)

    def test_missing_frontmatter_and_bad_name_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            package = copy_package(Path(tmp))
            (package / "SKILL.md").write_text(
                "---\nname: Bad Name\ndescription: A description.\n---\n\n# Skill\n",
                encoding="utf-8",
            )
            problems = validate_skill.validate(package)
            self.assertTrue(any("name must be lowercase hyphenated" in problem for problem in problems))

            (package / "SKILL.md").write_text(
                "---\ndescription: A description.\n---\n\n# Skill\n",
                encoding="utf-8",
            )
            problems = validate_skill.validate(package)
            self.assertTrue(any("missing required frontmatter field 'name'" in problem for problem in problems))

            (package / "SKILL.md").write_text("# No frontmatter\n", encoding="utf-8")
            problems = validate_skill.validate(package)
            self.assertTrue(any("missing YAML frontmatter" in problem for problem in problems))

    def test_broken_and_escaping_links_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            package = copy_package(Path(tmp))
            with (package / "README.md").open("a", encoding="utf-8") as handle:
                handle.write("\n[Missing](nope.md)\n[Escape](../outside.md)\n")
            problems = validate_skill.validate(package)
            self.assertTrue(any("broken local link: nope.md" in problem for problem in problems))
            self.assertTrue(any("link escapes package: ../outside.md" in problem for problem in problems))

    def test_unrouted_resource_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            package = copy_package(Path(tmp))
            (package / "references" / "extra.md").write_text("# Extra\n", encoding="utf-8")
            problems = validate_skill.validate(package)
            self.assertTrue(
                any("resource is not routed from SKILL.md: references/extra.md" in problem for problem in problems)
            )

    def test_python_syntax_error_is_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            package = copy_package(Path(tmp))
            with (package / "scripts" / "ukis.py").open("a", encoding="utf-8") as handle:
                handle.write("\ndef broken(:\n")
            problems = validate_skill.validate(package)
            self.assertTrue(any("scripts/ukis.py: Python syntax error" in problem for problem in problems))

    def test_workflow_hardening_problems_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            package = copy_package(Path(tmp))
            workflow = package / ".github" / "workflows" / "ci.yml"
            workflow.write_text(
                "name: CI\non: push\n\njobs:\n  test:\n    runs-on: ubuntu-latest\n"
                "    steps:\n      - uses: actions/checkout@v7\n",
                encoding="utf-8",
            )
            problems = validate_skill.validate(package)
            self.assertTrue(any("missing top-level permissions block" in problem for problem in problems))
            self.assertTrue(
                any("action is not pinned to a full commit SHA: actions/checkout@v7" in problem for problem in problems)
            )


if __name__ == "__main__":
    unittest.main()
