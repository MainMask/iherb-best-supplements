# Maintaining this skill

The source of truth is the repository https://github.com/MainMask/iherb-best-supplements (the skill lives in `skills/iherb-best-supplements/`; in a fork, use your fork's URL). When the user asks to change or improve this skill:
1. Attach and clone the repository and edit the files there, not a copy of the installed skill — the installed copy may be older than the repository.
2. Run `python3 skills/iherb-best-supplements/scripts/test_score.py` and `node skills/iherb-best-supplements/scripts/test_browser.js`, and walk through `references/regression-cases.md`; add a regression case for any behavior you change, and a line to `CHANGELOG.md`.
3. Commit and push to `main`. For a new version, change the `Version:` line at the top of `SKILL.md` (a test compares it with the changelog) and put a `## X.Y.Z — date` section at the top of `CHANGELOG.md` in the same push: GitHub Actions then runs the tests, creates tag and release `vX.Y.Z`, packs the skill and attaches `iherb-best-supplements.skill`. No tag push is needed. Afterwards check that the tag exists (`git ls-remote --tags origin`).
4. Send the user the packaged skill to save in Claude — saving is the user's step; say so.
If the repository can't be reached (no GitHub access in this session), still make the change and deliver the package, and tell the user which files changed so they can commit them.
