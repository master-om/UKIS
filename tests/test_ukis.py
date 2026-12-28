"""Tests for the offline UKIS briefing CLI."""

from __future__ import annotations

import contextlib
import io
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
CLI = SCRIPTS / "ukis.py"
sys.path.insert(0, str(SCRIPTS))

import ukis  # noqa: E402


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )


class BuildBriefTests(unittest.TestCase):
    def test_defaults(self) -> None:
        brief = ukis.build_brief("plate tectonics")
        self.assertEqual(brief["topic"], "plate tectonics")
        self.assertEqual(brief["level"]["id"], "beginner")
        self.assertEqual(brief["domain"]["id"], "general")
        self.assertEqual(brief["modes"], [])
        self.assertFalse(brief["evidence"]["research_required"])
        self.assertFalse(brief["interactive"]["enabled"])
        self.assertEqual(len(brief["framework"]), 7)
        self.assertEqual(len(brief["quality_gate"]), 10)
        self.assertIn("plate tectonics", brief["goal"])

    def test_topic_and_goal_are_normalized(self) -> None:
        brief = ukis.build_brief(
            "  compound\n\tinterest  ",
            goal="  Explain   it to a friend. ",
        )
        self.assertEqual(brief["topic"], "compound interest")
        self.assertEqual(brief["goal"], "Explain it to a friend.")
        self.assertEqual(brief["title"], "UKIS Explanation Brief: compound interest")

    def test_modes_are_validated_and_deduplicated_in_order(self) -> None:
        brief = ukis.build_brief(
            "gradient descent",
            level="intermediate",
            domain="technology",
            modes=["deep-dive", "step-by-step", "deep-dive"],
        )
        self.assertEqual([mode["id"] for mode in brief["modes"]], ["deep-dive", "step-by-step"])
        self.assertEqual(brief["level"]["id"], "intermediate")
        self.assertEqual(brief["domain"]["id"], "technology")

    def test_mode_may_be_a_single_string(self) -> None:
        brief = ukis.build_brief("inflation", modes="give-examples")
        self.assertEqual([mode["id"] for mode in brief["modes"]], ["give-examples"])
        self.assertTrue(any("Worked examples" in item for item in brief["techniques"]))

    def test_all_levels_and_domains_are_available(self) -> None:
        for level in ukis.LEVELS:
            with self.subTest(level=level):
                brief = ukis.build_brief("a topic", level=level)
                self.assertEqual(brief["level"]["label"], ukis.LEVELS[level]["label"])
        for domain in ukis.DOMAINS:
            with self.subTest(domain=domain):
                brief = ukis.build_brief("a topic", domain=domain)
                self.assertEqual(brief["domain"]["id"], domain)
                self.assertTrue(brief["domain"]["lens"])
                self.assertTrue(brief["domain"]["priorities"])

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            ukis.build_brief("   ")
        with self.assertRaises(ValueError):
            ukis.build_brief("x", level="guru")
        with self.assertRaises(ValueError):
            ukis.build_brief("x", domain="astrology")
        with self.assertRaises(ValueError):
            ukis.build_brief("x", modes=["deep-dive", "mind-reading"])

    def test_none_preserves_defaults_while_empty_and_non_string_raise(self) -> None:
        brief = ukis.build_brief("entropy", level=None, domain=None, goal=None)  # type: ignore[arg-type]
        self.assertEqual(brief["level"]["id"], "beginner")
        self.assertEqual(brief["domain"]["id"], "general")
        self.assertIn("Understand entropy well enough", brief["goal"])

        for kwargs in (
            {"level": ""},
            {"level": "   "},
            {"level": 123},
            {"domain": ""},
            {"domain": "   "},
            {"domain": 456},
            {"modes": ""},
            {"modes": [""]},
            {"modes": ["deep-dive", "   "]},
            {"goal": 789},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    ukis.build_brief("entropy", **kwargs)  # type: ignore[arg-type]

    def test_case_whitespace_normalization_and_blank_goal_fallback(self) -> None:
        brief = ukis.build_brief(
            "compound interest",
            level=" Intermediate ",
            domain=" FINANCE ",
            modes=["Deep-Dive", "deep-dive"],
            goal="   ",
        )
        self.assertEqual(brief["level"]["id"], "intermediate")
        self.assertEqual(brief["domain"]["id"], "finance")
        self.assertEqual([mode["id"] for mode in brief["modes"]], ["deep-dive"])
        self.assertEqual(
            brief["goal"],
            "Understand compound interest well enough to explain it, apply it, and recognize its limits.",
        )

    def test_research_mode_requires_evidence(self) -> None:
        brief = ukis.build_brief("current inflation rate", modes=["research-mode"])
        self.assertTrue(brief["evidence"]["research_required"])
        self.assertTrue(any("research mode requested" in driver for driver in brief["evidence"]["drivers"]))

    def test_time_sensitive_flag_requires_evidence(self) -> None:
        brief = ukis.build_brief("corporate tax rules", domain="law", time_sensitive=True)
        self.assertTrue(brief["evidence"]["research_required"])
        self.assertTrue(any("time-sensitive" in driver for driver in brief["evidence"]["drivers"]))
        markdown = ukis.brief_to_markdown(brief)
        self.assertIn("**Research required:** yes", markdown)
        self.assertIn("**If sources are unavailable:**", markdown)

    def test_time_sensitive_and_research_mode_combine_drivers(self) -> None:
        brief = ukis.build_brief(
            "central bank policy rate",
            modes=["research-mode"],
            time_sensitive=True,
        )
        self.assertTrue(brief["evidence"]["research_required"])
        self.assertEqual(
            brief["evidence"]["drivers"],
            [
                "time-sensitive or current facts flagged in the request",
                "research mode requested",
            ],
        )
        markdown = ukis.brief_to_markdown(brief)
        self.assertIn(
            "- **Why:** time-sensitive or current facts flagged in the request; research mode requested",
            markdown,
        )

    def test_teaching_modes_enable_checks(self) -> None:
        for mode in ("teach-me", "challenge-understanding"):
            with self.subTest(mode=mode):
                brief = ukis.build_brief("supply and demand", modes=[mode])
                self.assertTrue(brief["interactive"]["enabled"])

    def test_non_teaching_modes_do_not_force_checks(self) -> None:
        brief = ukis.build_brief("supply and demand", modes=["explain-simply", "compare"])
        self.assertFalse(brief["interactive"]["enabled"])

    def test_domain_priorities_flow_into_brief(self) -> None:
        brief = ukis.build_brief("bond yields", domain="finance", modes=["step-by-step"])
        priorities = " ".join(brief["domain"]["priorities"])
        self.assertIn("compounding", priorities)
        self.assertTrue(any("Step-by-step breakdowns" in item for item in brief["techniques"]))

    def test_markdown_rendering_contains_all_sections(self) -> None:
        brief = ukis.build_brief(
            "opportunity cost",
            level="elementary",
            domain="business",
            modes=["compare", "give-examples", "research-mode", "teach-me"],
            goal="Choose between two options.",
        )
        markdown = ukis.brief_to_markdown(brief)
        self.assertTrue(markdown.startswith("# UKIS Explanation Brief: opportunity cost\n"))
        for heading in (
            "## 1. Depth contract",
            "## 2. Domain lens:",
            "## 3. Requested modes",
            "## 4. Coverage map",
            "## 5. Recommended techniques",
            "## 6. Evidence and research",
            "## 7. Understanding checks",
            "## 8. Guardrails",
            "## 9. Final quality gate",
        ):
            self.assertIn(heading, markdown)
        for mode in brief["modes"]:
            self.assertIn(mode["directive"], markdown)
        for question in brief["quality_gate"]:
            self.assertIn(question, markdown)
        self.assertIn("- [ ] 10. Will a beginner genuinely understand", markdown)
        self.assertTrue(markdown.endswith("\n"))

    def test_markdown_rendering_without_modes(self) -> None:
        markdown = ukis.brief_to_markdown(ukis.build_brief("photosynthesis"))
        self.assertIn("No special mode selected", markdown)
        self.assertIn("Research required:** only if needed", markdown)
        self.assertIn("Enabled:** only when it adds genuine value", markdown)


class CatalogAndChecklistTests(unittest.TestCase):
    def test_catalog_counts_and_unique_labels(self) -> None:
        catalog = ukis.catalog_payload()
        self.assertEqual(len(catalog["levels"]), 5)
        self.assertEqual(len(catalog["modes"]), 12)
        self.assertEqual(len(catalog["domains"]), 11)
        self.assertEqual(len(catalog["framework"]), 7)
        mode_labels = [item["label"] for item in catalog["modes"]]
        self.assertEqual(len(mode_labels), len(set(mode_labels)))
        source_modes = {
            "Explain from zero",
            "Deep dive",
            "Explain simply",
            "Technical explanation",
            "Practical guide",
            "Compare",
            "Teach me",
            "Research mode",
            "Expert mode",
            "Step by step",
            "Give examples",
            "Challenge my understanding",
        }
        self.assertEqual(set(mode_labels), source_modes)

    def test_catalog_markdown(self) -> None:
        markdown = ukis.catalog_to_markdown(ukis.catalog_payload())
        self.assertIn("## Learner levels", markdown)
        self.assertIn("challenge-understanding", markdown)
        self.assertIn("## Domain lenses", markdown)
        self.assertIn("## Coverage map", markdown)

    def test_checklist_payload_and_markdown(self) -> None:
        checklist = ukis.checklist_payload()
        self.assertEqual(len(checklist["quality_gate"]), 10)
        self.assertTrue(checklist["guardrails"])
        markdown = ukis.checklist_to_markdown(checklist)
        self.assertIn("- [ ] 1. Is the explanation factually accurate?", markdown)
        self.assertIn("## Guardrails", markdown)


class CommandLineTests(unittest.TestCase):
    def test_brief_markdown_from_cli(self) -> None:
        result = run_cli(
            "brief",
            "opportunity",
            "cost",
            "--level",
            "intermediate",
            "--domain",
            "business",
            "--mode",
            "compare",
            "--mode",
            "give-examples",
            "--goal",
            "Choose between two options.",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("# UKIS Explanation Brief: opportunity cost", result.stdout)
        self.assertIn("**Level:** Intermediate", result.stdout)
        self.assertIn("**Compare:**", result.stdout)
        self.assertIn("**Give examples:**", result.stdout)

    def test_brief_json_from_cli(self) -> None:
        result = run_cli(
            "brief",
            "photosynthesis",
            "--level",
            "beginner",
            "--domain",
            "science",
            "--mode",
            "explain-from-zero",
            "--time-sensitive",
            "--format",
            "json",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["topic"], "photosynthesis")
        self.assertEqual(payload["level"]["id"], "beginner")
        self.assertTrue(payload["evidence"]["research_required"])
        self.assertEqual(payload["schema_version"], "1.0")

    def test_modes_command_json(self) -> None:
        result = run_cli("modes", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(len(payload["modes"]), 12)
        self.assertEqual(len(payload["levels"]), 5)

    def test_modes_command_markdown(self) -> None:
        result = run_cli("modes")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("## Learner levels", result.stdout)
        self.assertIn("## Special response modes", result.stdout)

    def test_checklist_command(self) -> None:
        result = run_cli("checklist")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("# UKIS final quality gate", result.stdout)
        self.assertIn("Never fabricate sources", result.stdout)

    def test_checklist_command_json(self) -> None:
        result = run_cli("checklist", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(len(payload["quality_gate"]), 10)
        self.assertTrue(payload["guardrails"])

    def test_whitespace_goal_cli_falls_back_to_default(self) -> None:
        result = run_cli("brief", "entropy", "--goal", "   ", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(
            payload["goal"],
            "Understand entropy well enough to explain it, apply it, and recognize its limits.",
        )

    def test_in_process_main_entrypoints_and_errors(self) -> None:
        for argv, expected_key in (
            (["brief", "opportunity cost", "--format", "json"], "topic"),
            (["modes", "--format", "json"], "modes"),
            (["checklist", "--format", "json"], "quality_gate"),
        ):
            with self.subTest(argv=argv):
                stdout = io.StringIO()
                stderr = io.StringIO()
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    code = ukis.main(argv)
                self.assertEqual(code, 0, stderr.getvalue())
                payload = json.loads(stdout.getvalue())
                self.assertIn(expected_key, payload)

        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = ukis.main(["brief", "   "])
        self.assertEqual(code, 2)
        self.assertIn("topic must be a non-empty string", stderr.getvalue())

        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as ctx:
                ukis.main(["brief", "x", "--level", "guru"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("invalid choice", stderr.getvalue())

    def test_version_alignment_across_cli_skill_and_changelog(self) -> None:
        skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        frontmatter_match = re.match(r"\A---\s*\r?\n(.*?)\r?\n---", skill_text, re.DOTALL)
        self.assertIsNotNone(frontmatter_match)
        assert frontmatter_match is not None
        version_match = re.search(
            r"^\s+version:\s*['\"]?([^'\"\s#]+)['\"]?",
            frontmatter_match.group(1),
            re.MULTILINE,
        )
        self.assertIsNotNone(version_match)
        assert version_match is not None

        changelog_text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        changelog_match = re.search(
            r"^##\s+\[([^\]]+)\]\s+-\s+\d{4}-\d{2}-\d{2}",
            changelog_text,
            re.MULTILINE,
        )
        self.assertIsNotNone(changelog_match)
        assert changelog_match is not None

        self.assertEqual(ukis.VERSION, version_match.group(1))
        self.assertEqual(ukis.VERSION, changelog_match.group(1))

    def test_version(self) -> None:
        result = run_cli("--version")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UKIS 1.0.0", result.stdout)

    def test_bad_choice_exits_with_usage_error(self) -> None:
        result = run_cli("brief", "x", "--level", "guru")
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid choice", result.stderr)

    def test_blank_topic_exits_with_error(self) -> None:
        result = run_cli("brief", "   ")
        self.assertEqual(result.returncode, 2)
        self.assertIn("topic must be a non-empty string", result.stderr)

    def test_unicode_topic_round_trips(self) -> None:
        result = run_cli("brief", "cafe\u0301 economics", "π", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["topic"], "cafe\u0301 economics \u03c0")


if __name__ == "__main__":
    unittest.main()
