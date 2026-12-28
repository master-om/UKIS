# Changelog

All notable changes to UKIS are recorded in this file. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions use [Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-28

### Added

- Portable skill entrypoint in `SKILL.md` covering the UKIS role, operating workflow, seven-level framework, five learner levels, twelve special modes, domain lenses, communication rules, research standards, safety boundaries, and final quality gate.
- Progressive-disclosure references: explanation framework and techniques, domain playbooks for ten domains plus other fields, research and evidence guidance, safety and boundaries, and a ten-question quality bar.
- Reusable templates for explanation briefs, learning plans, study notes, research briefs, and understanding checks.
- Offline Python CLI (`scripts/ukis.py`) with `brief`, `modes`, and `checklist` commands, Markdown and JSON output, mode composition, and a time-sensitivity flag.
- Structural validator (`scripts/validate_skill.py`) for required files, frontmatter, local Markdown links, resource routing, and Python syntax.
- Standard-library test suite for brief generation, CLI behavior, and package validation.
- Worked `compound-interest` example demonstrating the framework end to end.
- Repository documentation, changelog, `.gitignore`, and `.gitattributes`.
- Public-release files: MIT `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md`, and Contributor Covenant 2.1 `CODE_OF_CONDUCT.md`.
- GitHub issue templates, pull request template, Dependabot configuration for GitHub Actions, SHA-pinned CI workflows (required Ubuntu/Windows PR checks plus scheduled/manual macOS verification), and Python CodeQL scanning with job-scoped `security-events: write`.
- Validator checks for required release files, workflow permissions (including top-level write-scoping), quoted `uses:` pins, Python syntax across `scripts/` and `tests/`, and tests for those checks.
