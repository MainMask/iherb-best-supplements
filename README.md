# iHerb Best Supplements

An agent skill for Claude that builds an evidence-based **top-10 of supplements in an iHerb category** — creatine, L-theanine, caffeine, omega-3, vitamin D3 or any other — adds a short list of the 4–7 products worth choosing from, and keeps the top up to date.

It doesn't rank by marketing badges or star ratings alone. Every product is scored on verifiable data: independent lab tests, the brand's regulatory history, the label, price per dose and what unhappy buyers actually report. All scoring is done by a script, so the same data always gives the same order.

> Built and tested in Russian (the author's language); answers come in the language of the request. Instructions are in English to save context.

## What it does

| Mode | Example request |
| --- | --- |
| Full top-10 of a category | "Make a top-10 of creatine on iHerb: monohydrate, unflavored powder, $ per 5 g, reference raw material Creapure®" |
| Quick update of an existing shortlist | "Update prices in my L-theanine shortlist" — minutes instead of an hour |
| Review an existing top | "Check my caffeine top for errors" |
| Compare a new run with a past note | "Compare the result with my Notion note: what changed and why" |
| Check one candidate | "Should product X be in my top?" |
| Rank your own list or one brand | "Rank these five links from best to worst", "A top of NOW Foods fish oil only" |
| Prop 65 across several tops | "Which products in my tops carry a Prop 65 warning?" |
| Usage note (on request) | "Check my dosing notes against ISSN position stands" — uses the PubMed connector if available |

The output is a document plus a ready-to-paste Notion table: product (linked to iHerb), raw material, price, price per dose, pros, cons, best quality / best value / alternative / my pick, Prop 65 status and price date.

## Methodology in brief

1. **Filter.** One product — one row, in its largest package. Only the pure single-ingredient form you ask for. Blends (a second active ingredient in Supplement Facts), gummies and alternative forms (another salt, sustained release, liposomal…) go to exclusions with a one-line reason. Discontinued and out-of-stock products are listed separately. A product rated below 4.0 with 100+ reviews is excluded as mass dissatisfaction.
2. **Five criteria, 0–100 each** (default weights): verified quality 40, brand 15, composition 15, price 15, reviews 15.
   - **Verified quality** — evidence levels per product: **A** independent lab numbers (Labdoor, IFOS…), **B** a current NSF / USP certificate that tests content and contaminants, **C** a published batch COA, a public pass verdict, or an anti-doping certificate only, **D** bare badges ("Lab Tested", "GMP"). Certificates never carry over between versions of a product (regular → micronized, 150 mg → 200 mg, 450 g → 500 g).
   - **Brand** — age, line certificates, GMP in a registry, disclosed manufacturer, public COAs; penalties for FDA warning letters, failed independent tests and Prop 65 notices from the California Attorney General database. Unchecked penalties are flagged, never silently treated as clean.
   - **Composition** — reference raw material (Creapure®, Suntheanine®, PurCaf®…), clean excipients, whether the dose fits whole capsules and how many it takes.
   - **Price** — per typical dose of the active substance (elemental magnesium, not the salt; EPA+DHA, not fish oil), or per round amount of it where there's no exact dose, relative to the cheapest.
   - **Reviews** — Bayesian rating, slightly lowered for products with fewer than 50 reviews. Complaints confirmed by reading 1–3★ reviews of the first 5 and the recommended products are listed in the cons, not scored; normal properties of the substance (e.g. "felt no effect" for L-theanine) don't count. Five or more reports of a serious theme (counterfeit, foreign matter, spoilage, broken seal, underfill) stop the run and ask you.
3. **Prop 65.** A product with a California Prop 65 warning (on iHerb or the brand's site) can stay in the top, but always below every product without one, and never as a recommendation. For the first 5 and the recommended products the skill also looks at other shops: a product that two or more of them warn about keeps its place but is never recommended.
4. **Groups, not false precision.** Products within 3 points are shown as equal: one wrong brand fact moves a product that far.
5. **Honesty checks.** The script reports stale prices, products that rank high only because of a sale, new products and products with few reviews, and categories where verified data is so thin that brand and price decide the order.

## Requirements

- **Claude with code execution** (claude.ai or Claude Code) — the scoring runs in Python 3, standard library only.
- **Claude in Chrome** — strongly recommended. iHerb closes catalog pages 2+ and review texts to plain fetching; the bundled scripts in `scripts/browser/` read them in your own browser. Also used for the California AG, FDA and NSF registries.
- **Notion connector** — optional: finds your existing notes and keeps a brand database ("Supplement Brands") so brand checks aren't repeated every run. Nothing is written to Notion without your consent.
- **PubMed connector** — optional, for the usage-note mode.

## Install

- **claude.ai:** download `iherb-best-supplements.skill` from the latest release (or zip the `skills/iherb-best-supplements` folder) and upload it where you manage your skills.
- **Claude Code:** copy `skills/iherb-best-supplements` to `~/.claude/skills/` (personal) or `.claude/skills/` (project).

## Repository layout

```
skills/iherb-best-supplements/
├── SKILL.md                    # the skill: parameters, rules, stages, output format
├── references/
│   ├── iherb-access.md         # how to read iHerb pages, prices, reviews, brand sites
│   ├── presets.md              # category presets
│   ├── scoring.md              # scoring formulas
│   ├── scenarios.md            # own list, one brand, quick update, comparison
│   ├── maintenance.md          # how to change and release the skill
│   ├── brand-checks.md         # brand fields, registries, Notion brand database
│   └── regression-cases.md     # cases from real runs to re-check after any edit
└── scripts/
    ├── score.py                # all scoring (input format in the header)
    ├── notion_brands.py        # Notion brand database rows → score.py input
    ├── test_score.py           # automated tests of the scoring
    ├── test_browser.js         # automated tests of the browser scripts' parsing rules
    ├── fixtures/               # frozen real runs (creatine, L-theanine, omega-3, vitamin D3, calcium + magnesium, guarana, Dec 2026)
    └── browser/                # JavaScript for Claude in Chrome: catalog, products, reviews, registries
```

## Tests

```bash
python3 skills/iherb-best-supplements/scripts/test_score.py
node skills/iherb-best-supplements/scripts/test_browser.js
```

The tests cover scoring, groups, dose fit, Prop 65 ordering, complaint flags, the rating floor, the Notion round trip, duplicate packages, and frozen creatine, L-theanine, omega-3, vitamin D3, calcium + magnesium and guarana runs whose order must not change unless the methodology changes on purpose. The second file checks the parsing rules of the browser scripts. They run on every push via GitHub Actions. A new `## X.Y.Z` section at the top of `CHANGELOG.md` pushed to `main` creates release `vX.Y.Z` with `iherb-best-supplements.skill` attached — no manual tagging or packing. After editing the skill text, also walk through `references/regression-cases.md`.

## Limitations

- **Prices.** iHerb redirects many countries to a regional site with local currency. By default the skill takes USD from the US pages (name another region to use its prices and stock), which are sometimes cached copies; it then shows the copy date or marks the price "≈".
- **Paywalled tests.** ConsumerLab and some Labdoor results are behind a paywall. The skill never retells paywalled numbers; a failure in a review that doesn't name the product leaves the brand's field "unchecked".
- **Prop 65** is a California warning law, not a finding that a product is unsafe; the skill only treats it as a ranking rule.
- **Not medical advice.** The skill compares products; it doesn't decide whether you should take a supplement or at what dose. It only points out label servings above an official upper limit. Talk to a healthcare professional.

## A note on iHerb's terms

iHerb's Terms of Use ask users to access the site only through the interface iHerb provides. The browser scripts run inside your own browser session, at human pace, for personal research, and send nothing anywhere except to iHerb itself. You're responsible for using them in line with iHerb's current terms; if in doubt, use the skill without the browser scripts (catalog page 1 and product pages only).

## Contributing

Issues and pull requests are welcome — especially presets for new categories (form, format, dose, reference raw material, normal properties not penalized in reviews) and fixes for iHerb page changes. Please run the tests and add a regression case for any behavior you change.

## License

[MIT](LICENSE)
