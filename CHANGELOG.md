# Changelog

## 1.1.0 — 2026-12-13

- Releases are built automatically: a new version section at the top of this changelog, pushed to `main`, runs the tests, creates the tag and release, packs the skill and attaches `iherb-best-supplements.skill`.
- New section «Maintaining this skill» in `SKILL.md`: the repository is the source of truth; changes are tested, pushed and released from it.

## 1.0.0 — 2026-12-13

First public release, after test runs on creatine and L-theanine (December 2026).

- Five-criterion scoring in `score.py` with evidence levels A–D, Bayesian reviews, Prop 65 ordering, robustness, near-tie, sale and new-product checks.
- Complaint themes from 1–3★ reviews with serious themes weighted far above minor ones; manual review at 5+ serious reports; 1–3★ share against the category.
- Rating floor: below 4.0 with 100+ reviews is excluded.
- Brand checks against FDA warning letters, the California AG Prop 65 database and the NSF registry, with an optional Notion brand database.
- Quick update mode from a saved `data.json`.
- Browser scripts for Claude in Chrome: catalog, product pages, reviews, registries.
- PubMed for the usage-note mode.
- 26 automated tests and a frozen creatine run.
