"""Structural validation tests for the UKIS package."""

from __future__ import annotations

import contextlib
import io
import re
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


def top_level_yaml_block(text: str, key: str) -> str:
    """Return a top-level YAML key block from key: until the next top-level key."""
    lines = text.splitlines()
    captured: list[str] = []
    in_block = False
    for line in lines:
        if not in_block:
            if re.match(rf"^{re.escape(key)}:\s*(?:#.*)?$", line) or re.match(
                rf"^{re.escape(key)}:\s+\S", line
            ):
                in_block = True
                captured.append(line)
            continue
        if line.strip() and not line[:1].isspace() and not line.lstrip().startswith("#"):
            break
        captured.append(line)
    return "\n".join(captured)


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

    def test_repository_workflow_policies(self) -> None:
        workflows = ROOT / ".github" / "workflows"

        ci_text = (workflows / "ci.yml").read_text(encoding="utf-8")
        ci_on = top_level_yaml_block(ci_text, "on")
        self.assertRegex(ci_on, r"\bpush\b")
        self.assertRegex(ci_on, r"\bpull_request\b")
        self.assertIn("ubuntu-latest", ci_text)
        self.assertIn("windows-latest", ci_text)
        self.assertNotIn("macos-latest", ci_text)

        macos_path = workflows / "macos.yml"
        self.assertTrue(macos_path.is_file(), "missing .github/workflows/macos.yml")
        macos_text = macos_path.read_text(encoding="utf-8")
        macos_on = top_level_yaml_block(macos_text, "on")
        self.assertNotRegex(macos_on, r"\bpull_request\b")
        self.assertNotRegex(macos_on, r"\bpush\b")
        self.assertIn("macos-latest", macos_text)

        codeql_path = workflows / "codeql.yml"
        self.assertTrue(codeql_path.is_file(), "missing .github/workflows/codeql.yml")
        codeql_text = codeql_path.read_text(encoding="utf-8")
        codeql_top_perms = top_level_yaml_block(codeql_text, "permissions")
        self.assertTrue(codeql_top_perms, "codeql.yml must declare top-level permissions")
        self.assertNotRegex(codeql_top_perms, r"\bwrite\b|write-all")

        jobs_block = top_level_yaml_block(codeql_text, "jobs")
        analyze_match = re.search(
            r"(?ms)^  analyze:\s*\n(.*?)(?=^  [A-Za-z0-9_-]+:\s*$|\Z)",
            jobs_block,
        )
        self.assertIsNotNone(analyze_match, "codeql.yml must define an analyze job")
        assert analyze_match is not None
        self.assertRegex(analyze_match.group(1), r"(?m)^\s+security-events:\s*write\b")
        self.assertEqual(len(re.findall(r"security-events:\s*write\b", codeql_text)), 1)

        codeql_uses = [
            action.strip("'\"")
            for action in validate_skill.USES_RE.findall(codeql_text)
            if "github/codeql-action" in action
        ]
        self.assertTrue(codeql_uses, "codeql.yml must use github/codeql-action")
        for action in codeql_uses:
            self.assertRegex(action, validate_skill.SHA_PIN_RE)


class FrontmatterParserTests(unittest.TestCase):
    def test_quoted_values_are_unquoted(self) -> None:
        fields, problems = validate_skill.parse_frontmatter(
            "---\nname: 'quoted-skill'\ndescription: \"Quoted description.\"\n---\n"
        )
        self.assertEqual(problems, [])
        self.assertEqual(fields, {"name": "quoted-skill", "description": "Quoted description."})

    def test_duplicate_key_and_unsupported_line_are_reported(self) -> None:
        _, problems = validate_skill.parse_frontmatter(
            "---\nname: ukis\nname: ukis-two\nbad line without colon\n---\n"
        )
        self.assertTrue(any("duplicate frontmatter field 'name'" in p for p in problems))
        self.assertTrue(any("unsupported frontmatter line" in p for p in problems))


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

            (package / "SKILL.md").write_text(
                "---\nname: valid-name\ndescription: \"   \"\n---\n\n# Skill\n",
                encoding="utf-8",
            )
            problems = validate_skill.validate(package)
            self.assertTrue(
                any("missing required frontmatter field 'description'" in problem for problem in problems)
            )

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
                "    steps:\n      - uses: \"actions/checkout@v7\"\n",
                encoding="utf-8",
            )
            problems = validate_skill.validate(package)
            self.assertTrue(any("missing top-level permissions block" in problem for problem in problems))
            self.assertTrue(
                any("action is not pinned to a full commit SHA: actions/checkout@v7" in problem for problem in problems)
            )

    def test_workflow_permissions_modes_and_top_level_write_scoping(self) -> None:
        sha = "3d3c42e5aac5ba805825da76410c181273ba90b1"
        base_job = (
            "name: Test\non: push\n\n{perms}\n\n"
            "jobs:\n  analyze:\n    runs-on: ubuntu-latest\n"
            "    permissions:\n      security-events: write\n"
            f"    steps:\n      - uses: actions/checkout@{sha}\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            package = copy_package(Path(tmp))
            workflow = package / ".github" / "workflows" / "ci.yml"

            for valid_perms in ("permissions: {}", "permissions: read-all"):
                with self.subTest(valid_perms=valid_perms):
                    workflow.write_text(base_job.format(perms=valid_perms), encoding="utf-8")
                    problems = validate_skill.validate(package)
                    self.assertFalse(
                        any(".github/workflows/ci.yml" in problem for problem in problems),
                        problems,
                    )

            workflow.write_text(base_job.format(perms="permissions: write-all"), encoding="utf-8")
            problems = validate_skill.validate(package)
            self.assertTrue(any("uses write-all permissions" in problem for problem in problems))

            workflow.write_text(
                base_job.format(perms="permissions:\n  security-events: write"),
                encoding="utf-8",
            )
            problems = validate_skill.validate(package)
            self.assertTrue(
                any(
                    ".github/workflows/ci.yml" in problem and ("write" in problem or "permissions" in problem)
                    for problem in problems
                ),
                problems,
            )

    def test_non_utf8_markdown_and_workflow_files_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            package = copy_package(Path(tmp))
            (package / "README.md").write_bytes(b"\xff\xfe\xfd")
            (package / ".github" / "workflows" / "ci.yml").write_bytes(b"\xff\xfe\xfd")
            problems = validate_skill.validate(package)
            self.assertTrue(any("README.md: not valid UTF-8" in problem for problem in problems), problems)
            self.assertTrue(
                any(".github/workflows/ci.yml: not valid UTF-8" in problem for problem in problems),
                problems,
            )

    def test_main_return_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing"
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                self.assertEqual(validate_skill.main([str(missing)]), 2)

            package = copy_package(Path(tmp))
            (package / "SKILL.md").write_text("# Broken\n", encoding="utf-8")
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                self.assertEqual(validate_skill.main([str(package)]), 1)

        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            self.assertEqual(validate_skill.main([str(ROOT)]), 0)


if __name__ == "__main__":
    unittest.main()
