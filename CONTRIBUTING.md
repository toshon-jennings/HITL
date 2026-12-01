# Contributing to HITL.md

Thank you for helping improve the `HITL.md` (Human-in-the-Loop Ledger) convention!

## 1. High-Impact Ways to Contribute
- **Domain examples (`examples/`):** Add realistic `HITL.md` ledgers for new domains (e.g., mobile apps, data pipelines, design systems, infrastructure repos).
- **Validator & test coverage (`scripts/`):** Add edge-case unit tests or improve diagnostics in `scripts/validate_hitl.py` while keeping zero external dependencies.
- **Agent skill & integration guides (`skills/`):** Refine `skills/hitl-md/SKILL.md` or add clear pointer snippets for additional coding agent harnesses.
- **Documentation clarity (`README.md`):** Tighten wording, fix typos, or clarify edge cases without bloating the spec.

## 2. Human & AI Agent Standards
- **Visible files only:** Keep conventions, skills, and documentation in visible root files/folders (no hidden dotfiles except `.github/` templates).
- **Zero runtime dependencies:** Tools in `scripts/` must use standard-library modules only (Python 3 stdlib) so anyone can run them without installing packages.
- **Rule of 2:** If a verification check fails twice on the same root cause, stop and document the exact error in the PR or issue rather than forcing a workaround.
- **Mobile & web edits welcome:** Documentation, `examples/`, and `SKILL.md` improvements can be edited directly in the GitHub web or mobile UI.

## 3. 60-Second Verification Gate
Run these commands from the repository root before opening a Pull Request—both must exit `0`:

```bash
python3 -m unittest discover -s scripts -v
python3 scripts/validate_hitl.py examples/cli-tool-example.md examples/web-app-example.md
python3 scripts/validate_hitl.py HITL.md --allow-template
```

## 4. 3-Step Pull Request Workflow
1. **Fork & Branch:** Fork the repo and create a focused branch (`git checkout -b feat/your-improvement`).
2. **Verify Locally:** Run the verification gate above and confirm all tests and example ledgers pass.
3. **Submit PR:** Open a Pull Request describing *what* changed, *why* it helps, and paste your verification output.

## 5. IP Safety & Public Domain (CC0 1.0)
All contributions must be original clean-room work (no third-party proprietary code or copyrighted dumps). By contributing, you agree that your submissions are dedicated to the public domain under this repository's [CC0 1.0 Universal](LICENSE) license.
