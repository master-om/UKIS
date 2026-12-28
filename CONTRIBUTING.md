# Contributing to UKIS

Thanks for your interest in improving UKIS. Contributions of fixes, clearer explanations, better templates, tests, and documentation are welcome.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md). By submitting a contribution, you agree that it is licensed under the same [MIT License](LICENSE) that covers this project.

## Before you start

- For small fixes and documentation improvements, open a pull request directly.
- For large changes, new modes, or structural redesigns, open an issue first so the approach can be discussed.
- Report security problems privately as described in [SECURITY.md](SECURITY.md), never in a public issue.
- Do not include secrets, personal data, private local paths, or unlicensed third-party content in any file, example, issue, or commit.

## Development setup

UKIS requires Python 3.10 or newer and has no third-party runtime dependencies. From the repository root on Windows:

```powershell
python scripts/validate_skill.py .
python -m unittest discover -s tests -v
python scripts/ukis.py modes
python scripts/ukis.py brief "compound interest" --domain finance --mode give-examples
```

On macOS or Linux, use `python3` if `python` is not available. If you edit Python files and want to avoid creating `__pycache__` folders, set `PYTHONDONTWRITEBYTECODE=1` for the session.

## What to change

- **Skill behavior or rules:** update `SKILL.md` and the relevant file in `references/`. Keep `SKILL.md` concise and route detailed material through links.
- **New reference or template:** add the file and add a row for it in the resource routing table in `SKILL.md`. The validator requires every file in `references/` and `templates/` to be routed from `SKILL.md`.
- **New mode, domain, or level:** update the data dictionaries in `scripts/ukis.py`, document it in `SKILL.md` (and `references/domain-playbooks.md` for a domain), and update the relevant tests.
- **Example explanations:** show your work for calculations, label illustrative numbers, and avoid presenting general education as individualized professional advice.
- **CI or security files:** pin GitHub Actions to full commit SHAs and keep workflow permissions minimal.

## Quality and accuracy standards

- Never invent a fact, statistic, quotation, or citation. If you add a worked example, verify the numbers.
- Distinguish established facts, theories, assumptions, estimates, opinions, and unknowns.
- Do not claim a platform, renderer, or integration is verified unless you actually ran it and can describe the evidence.
- Keep instructions content-neutral and platform-neutral where possible. Do not add requirements to install unverified binaries or expose credentials.
- Preserve the core UKIS commitments: depth matched to the learner, relevant limitations, honest uncertainty, and a final quality check.

## Tests and checks

Before opening a pull request, run:

```powershell
python scripts/validate_skill.py .
python -m unittest discover -s tests -v
```

If you change Markdown, check that local links still resolve. If you change Python, check that the code compiles under Python 3.10 or newer. CI runs the validator and tests on Ubuntu and Windows.

## Pull request checklist

- [ ] The change has a clear purpose and stays focused.
- [ ] `python scripts/validate_skill.py .` passes.
- [ ] `python -m unittest discover -s tests -v` passes.
- [ ] Documentation and `CHANGELOG.md` are updated when behavior or structure changes.
- [ ] No secrets, personal data, local machine paths, or unlicensed content are included.
- [ ] New factual claims or examples have been verified and their sources or calculations are clear.

## Reporting bugs and requesting features

Use the GitHub issue templates. For accuracy problems, include the prompt or question, the problematic part of the answer, what you expected, and a reliable source if you have one. For factual disputes, do not include personal or confidential information.
