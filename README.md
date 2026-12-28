# Universal Knowledge Intelligence System (UKIS)

[![CI](https://github.com/master-om/UKIS/actions/workflows/ci.yml/badge.svg)](https://github.com/master-om/UKIS/actions/workflows/ci.yml)

A portable AI skill and offline briefing toolkit for deep, accurate explanations across every domain. UKIS is designed to build genuine understanding, not just deliver answers.

> **Golden rule:** Never confuse a short answer with a good explanation, or a long answer with a complete explanation. Prioritize accuracy, clarity, depth, logical progression, and genuine understanding.

## What this repository gives you

- **A portable skill** in [SKILL.md](SKILL.md) that turns any compatible AI agent into a Universal Knowledge Expert, Master Teacher, Researcher, and Personal Learning Mentor.
- **A complete explanation framework**: seven levels, from the big picture to consolidation and active recall.
- **Five depth levels and twelve special modes**, including Explain from zero, Deep dive, Compare, Teach me, Research mode, and Challenge my understanding.
- **Domain playbooks** for science, mathematics, technology, business, finance, history, psychology, law, engineering, education, and other fields.
- **Research and safety standards** that keep claims sourced, dated, qualified, and honest.
- **Reusable templates** for briefs, learning plans, study notes, research briefs, and understanding checks.
- **A dependency-free Python CLI** that generates consistent explanation briefs for any topic.
- **Structural validation, tests, and CI** for the package itself.

## Quick start

### Use UKIS as an agent skill

1. Install [`SKILL.md`](SKILL.md) with its `references/`, `templates/`, and `scripts/` folders wherever your agent platform discovers skills, or attach `SKILL.md` as system instructions in a chat.
2. Skill discovery paths differ between platforms; check your agent's documentation. This repository validates package structure only and does not claim platform-specific installation testing.
3. Ask a question or invoke a mode:

```text
Explain from zero: how does a lithium-ion battery store energy?
Deep dive: why do interest rates affect bond prices?
Compare TCP and UDP for a beginner, with examples.
Teach me Bayesian updating. Start easy and quiz me as we go.
Research mode: what changed in EU AI Act compliance deadlines in 2026?
Challenge my understanding of photosynthesis.
```

UKIS loads only the reference files needed for the request, then applies the relevant domain lens, research rules, safety boundaries, and final quality gate.

### Use the offline briefing CLI

The CLI requires Python 3.10 or newer and uses only the standard library. It does not call a language model or browse the web.

```powershell
python scripts/ukis.py modes
python scripts/ukis.py checklist

python scripts/ukis.py brief "compound interest" `
  --level beginner `
  --domain finance `
  --mode give-examples `
  --mode step-by-step

python scripts/ukis.py brief "current corporate tax rules" `
  --domain law `
  --mode research-mode `
  --time-sensitive `
  --format json
```

On macOS or Linux, replace PowerShell backticks with `\` line continuations.

`brief` options:

| Option | Values | Default |
| --- | --- | --- |
| `--level` | `beginner`, `elementary`, `intermediate`, `advanced`, `expert` | `beginner` |
| `--domain` | `general`, `business`, `science`, `mathematics`, `technology`, `finance`, `history`, `psychology`, `law`, `engineering`, `education` | `general` |
| `--mode` | `explain-from-zero`, `deep-dive`, `explain-simply`, `technical`, `practical-guide`, `compare`, `teach-me`, `research-mode`, `expert-mode`, `step-by-step`, `give-examples`, `challenge-understanding` | none |
| `--goal` | What the learner should be able to do afterward | A default understanding goal |
| `--time-sensitive` | Flag current facts that must be researched and dated | off |
| `--format` | `markdown`, `json` | `markdown` |

Repeat `--mode` to combine modes. The generated brief is a planning artifact: give it to the agent alongside the topic, or use it as a checklist for your own explanation.

## How UKIS works

1. **Diagnose** the topic, goal, learner level, domain, requested modes, and whether the question is ambiguous, time-sensitive, or high-stakes.
2. **Route** to the needed references and templates.
3. **Plan** from the learner's starting point, using the appropriate domain lens and techniques.
4. **Explain** with the seven-level framework, covering WHAT, WHY, HOW, WHERE, WHEN, WHO, and WHAT IF for important concepts.
5. **Verify** time-sensitive, contested, or externally checkable claims and cite sources actually consulted.
6. **Check understanding** with progressive questions and feedback when teaching or when it adds value.
7. **Run the quality gate** and repair gaps before delivery.

### Seven-level coverage map

| Level | Purpose |
| --- | --- |
| 1. Introduction and big picture | Orient the learner with plain language, purpose, context, and a simple example. |
| 2. Fundamentals and background | Establish prerequisites, terminology, principles, assumptions, and components. |
| 3. Detailed explanation | Explain each component, how they interact, the mechanism, steps, and variations. |
| 4. Advanced understanding | Cover technical detail, professional practice, edge cases, competing views, and open questions. |
| 5. Practical applications | Connect to real cases, tools, implementation, challenges, and common mistakes. |
| 6. Critical thinking and deeper insight | Surface misconceptions, trade-offs, causes, alternatives, and expert perspectives. |
| 7. Consolidation | Summarize, connect ideas, provide a glossary, set exercises, and point to next steps. |

Levels are a coverage map, not a rigid heading template. Sections that are not relevant may be omitted; relevant sections are never dropped merely to shorten an answer.

## Repository map

```text
UKIS/
├── SKILL.md                          # Skill entrypoint and operating instructions
├── README.md                         # This file
├── LICENSE                           # MIT License
├── SECURITY.md                       # Private vulnerability reporting policy
├── CONTRIBUTING.md                   # Contribution and quality guidelines
├── CODE_OF_CONDUCT.md                # Contributor Covenant 2.1
├── CHANGELOG.md                      # Version history
├── .github/
│   ├── workflows/
│   │   ├── ci.yml                    # Ubuntu and Windows validation and tests
│   │   ├── codeql.yml                # Python CodeQL code scanning
│   │   └── macos.yml                 # Scheduled and manual macOS verification
│   ├── dependabot.yml                # Weekly GitHub Actions updates
│   ├── ISSUE_TEMPLATE/               # Bug report, feature request, security link
│   └── PULL_REQUEST_TEMPLATE.md      # Contribution checklist
├── references/
│   ├── explanation-framework.md      # Seven levels, techniques, question patterns
│   ├── domain-playbooks.md           # Lenses for ten domains plus other fields
│   ├── research-and-evidence.md      # Source quality, verification, citations, uncertainty
│   ├── safety-and-boundaries.md      # High-stakes topics, privacy, integrity
│   └── quality-bar.md                # Ten-question gate and self-repair moves
├── templates/
│   ├── explanation-brief.md          # Pre-explanation plan
│   ├── learning-plan.md              # Multi-session curriculum
│   ├── study-notes.md                # Consolidation and revision notes
│   ├── research-brief.md             # Research-mode output
│   └── understanding-check.md        # Teach-me and challenge sessions
├── examples/
│   └── compound-interest.md          # Worked beginner finance explanation
├── scripts/
│   ├── ukis.py                       # Offline brief, catalog, and checklist CLI
│   └── validate_skill.py             # Structure, metadata, link, and workflow checker
└── tests/
    ├── test_ukis.py                  # CLI and brief-generation tests
    └── test_package.py               # Structural validation tests
```

## Validate and test

Run the package checker:

```powershell
python scripts/validate_skill.py .
```

Run the test suite:

```powershell
python -m unittest discover -s tests -v
```

The validator checks the presence of required files, `SKILL.md` frontmatter fields, local Markdown links, routing of every reference and template from `SKILL.md`, Python syntax, top-level workflow permissions, and full-commit-SHA pinning for GitHub Actions. It does **not** execute the skill inside an agent, verify factual accuracy of explanations, or prove compatibility with a particular platform. The unit tests exercise the offline CLI and validator with Python's standard library; they do not call an LLM or the web.

Continuous integration runs the validator and tests on Ubuntu and Windows (Python 3.10 and 3.12) on pushes and pull requests, runs macOS verification on a weekly schedule and manual dispatch, and runs CodeQL analysis for Python. Dependabot checks the pinned GitHub Actions weekly.

## Customize

- **Add a domain:** add an entry to `DOMAINS` and `TECHNIQUE_BY_DOMAIN` in `scripts/ukis.py`, add its CLI option automatically through those dictionaries, and append a playbook to `references/domain-playbooks.md`.
- **Change the default depth:** edit the personalization section in `SKILL.md` and the `default="beginner"` arguments in `scripts/ukis.py`.
- **Add a mode:** add it to `MODES` and `TECHNIQUE_BY_MODE` in `scripts/ukis.py`, document it in `SKILL.md`, and update the tests that assert the catalog counts.
- **Add a template:** create it in `templates/` and add a row to the resource routing table in `SKILL.md`; the validator requires every template and reference to be routed from `SKILL.md`.

After changes, rerun the validator and tests.

## Limitations

- UKIS is an instruction package plus an offline planning CLI. It is not a language model, a search engine, or a substitute for one.
- Research quality depends on the host agent's tools and on the sources actually consulted. The CLI only marks when research is required; it does not fetch or verify sources.
- No explanation system can guarantee factual accuracy through structure alone. Check high-stakes claims against current authoritative sources.
- Content is general education. It is not individualized medical, legal, financial, engineering, or other professional advice.

## Security

Please report vulnerabilities privately through GitHub's [private vulnerability reporting](https://github.com/master-om/UKIS/security/advisories/new), not in a public issue. See [SECURITY.md](SECURITY.md) for scope, safe research guidelines, and what to include in a report.

The repository contains no secrets and no third-party runtime dependencies. GitHub Actions are pinned to full commit SHAs, workflow permissions default to read-only (with `security-events: write` scoped strictly to the CodeQL analysis job), and changes are checked by CI and CodeQL. Secret scanning, push protection, private vulnerability reporting, Dependabot alerts, and `main` branch protection are enabled on GitHub.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) for the development setup, quality standards, and pull request checklist. By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

Released under the [MIT License](LICENSE).

## Lineage

UKIS adapts the *Universal Deep Explanation & Knowledge Master System* into a modular, portable skill package with progressive-disclosure references, reusable templates, an offline brief generator, and structural tests. The seven-level framework, twelve special modes, five learner levels, domain lenses, research standards, safety boundaries, and ten-question quality gate are preserved and operationalized here.

See [CHANGELOG.md](CHANGELOG.md) for version history and the [worked compound-interest example](examples/compound-interest.md) to see the framework in action.
