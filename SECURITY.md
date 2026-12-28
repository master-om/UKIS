# Security policy

## Supported versions

Security fixes are applied to the latest commit on the `main` branch. Older commits and forks are not maintained by this project.

## Reporting a vulnerability

**Do not report security vulnerabilities in public issues, discussions, or pull requests.**

Use GitHub's private vulnerability reporting:

1. Open the repository's **Security** tab.
2. Select **Report a vulnerability**.
3. Describe the issue in the private advisory form.

Direct link: [Report a vulnerability](https://github.com/master-om/UKIS/security/advisories/new)

Please include:

- A clear description of the problem and its impact.
- The affected files, commit, or version.
- Steps to reproduce or a minimal proof of concept, if safe to share.
- Any suggested remediation.
- Whether you would like public credit after a fix is released.

This is a volunteer project, so response times are best effort. Reports are reviewed as soon as practical, and valid issues are fixed before details are disclosed publicly. Please allow reasonable time for a fix before public disclosure.

## In scope

- Vulnerabilities in `scripts/ukis.py`, `scripts/validate_skill.py`, tests, templates, or CI configuration.
- Secret leakage or unsafe repository configuration introduced by this project.
- Instructions in `SKILL.md` or `references/` that could cause an AI agent to expose secrets, execute untrusted commands, exfiltrate data, or ignore its safety boundaries.
- Links or dependencies that have been compromised or replaced with malicious content.
- Prompt-injection weaknesses in how the skill tells an agent to handle untrusted external content.

## Out of scope

- Factual mistakes or hallucinations produced by a third-party AI model that is not following the skill instructions. Please open a normal accuracy issue with a concrete example instead.
- Vulnerabilities in GitHub, a browser, an agent platform, or another third-party service.
- Social engineering, physical attacks, or denial-of-service through intentionally huge inputs.
- Reports that require testing against systems or data you do not own or have permission to test.

## Research guidelines

Good-faith security research is welcome. When testing:

- Work only on your own copy or a fork, and only with data you are authorized to use.
- Do not access, modify, or delete other people's data.
- Do not degrade the service for others or run destructive or resource-exhausting tests.
- Do not use social engineering or phishing against maintainers or contributors.
- Keep details private until a fix is available or a disclosure date is agreed.

## What this project does not guarantee

UKIS is an instruction package and an offline CLI. It does not provide factual verification by itself, and it is not a substitute for professional medical, legal, financial, or engineering advice. See [Limitations](README.md#limitations) for details.
