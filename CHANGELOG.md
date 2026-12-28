# Changelog

## 2.1.1 — 2026-12-28

After a test run on magnesium. Scores and places don't change.

- Calcium and magnesium: a product whose stated amount can't come from its salt is listed separately instead of entering the top. Such labels look cheap per dose.

## 2.1.0 — 2026-12-28

After a test run on calcium. Scores and places don't change.

- `products.js`: "Reproductive harm. Prop 65" is a warning. Only the reverse order of words was recognized, so such a product could enter the top as clean.
- `score.py`: upper limits are checked for every version of the first 12 brands, not only the best one.
- A short list after the table: 4–7 products, each with its own role, without untested duplicates. The top itself stays the same.

## 2.0.0 — 2026-12-27

Simpler: scoring terms that never changed a result are gone, the rules carry no case histories, and close scores are shown as equal. Checked on six frozen runs: no product leaves a top 10; places change only in L-theanine (2nd and 3rd swap).

- Groups instead of false precision: products within 3 points are equal. One wrong brand fact moves a product that far. This replaces the near-tie and robustness reports.
- One set of weights (40/15/15/15/15) for every category. Totals of tops without certified products differ from version 1.
- Complaints and high oxidation (TOTOX) are no longer scored: they are flagged and go to cons. A serious theme with 5+ reports still asks the user.
- Reviews are read for the first 5 and the recommended products instead of 12. The old `complaints_penalty` field is ignored.
- A plant in the NSF registry counts as a disclosed manufacturer if its address matches the brand site.
- `SKILL.md` is 45 % shorter. Cases with brands and dates are only in `references/regression-cases.md`; a test keeps dated cases out of the rules.

## 1.8.3 — 2026-12-27

After a test run on guarana. Formulas and weights don't change, and the frozen tops keep their order.

- FDA letters: the FDA database can miss older ones, so the first 5 brands also get one web search. It showed nothing for the maker of Source Naturals, whose 2016 letter decides 1st place in guarana.
- The first 5 brands get FDA and GMP checked again in every full run, even with a fresh record in the brand database; differences are named.
- `score.py`: "few reviews" is separate from "new product": KAL Guarana, on iHerb since 2010, was called new.
- `score.py`: new flags for a composition criterion that doesn't separate the products and for a top of fewer than 5 brands, with a short output for the latter.
- `SKILL.md` states its version; a test compares it with this file.
- New presets: zinc and guarana. New frozen run: guarana.

## 1.8.2 — 2026-12-27

Simplified without changing the method: scores, places and the script output are the same.

- SKILL.md is another tenth shorter: long rules are split into short points, repeated explanations are removed, formulas are only in `references/scoring.md`.
- `score.py`: the long `main` is split into one function per report.
- The calcium + magnesium preset has `keep` and `exclude` for `catalog.js`: without them the catalog filter dropped every "Calcium & Magnesium" product as a blend.

## 1.8.1 — 2026-12-27

Scores and places don't change.

- Prop 65 in other shops is limited: one web search per product, only for the first 5 and the recommended products; stop at two shops; a failed search never blocks the output. On calcium + magnesium one search per product was enough and found an Amazon warning for Solgar.
- One shop with a warning: the product can be recommended, but the warning is named in the same sentence.
- SKILL.md is about a quarter shorter: presets, scoring formulas, other requests and maintenance are in `references/` and read when needed.
- After a walk through the regression cases: the pick lines of the Notion template follow rule 1 in full, the quick update keeps `prop65_retailers`, references to rules are corrected.
- New test: every reference file named in the skill exists and is named in SKILL.md.

## 1.8.0 — 2026-12-27

After a test run on calcium + magnesium. The frozen L-theanine and omega-3 tops don't change. Creatine keeps its first six places, vitamin D3 its first five; below them a few places move. In calcium + magnesium Thorne, the only certified product, is 1st instead of NOW.

Scoring:
- A current NSF or USP certificate on a product keeps the base weights (40/15/15/15/15), like level A. Before, the cheapest untested product could overtake the only certified one. A one-lot report ordered by the seller still doesn't.
- A product without reviews (`rating: null`) no longer shifts the category mean.

Rules:
- Prop 65 is also checked in other shops for the top 10. A product that two or more shops warn about keeps its place but is never recommended.
- Every product named as an option, also outside the top, is checked for discontinuation, stock, composition and Prop 65.
- Label servings above the adult upper limit are named in cons with a safe number of units.
- After the top: near variants with an extra active, and the price of buying a combination separately.
- Labels in the note are written in full words; "⚠" is only for risks.
- NSF is searched by hyphenated and short spellings too; hidden ConsumerLab results and the missing test dates are named.
- New preset: calcium + magnesium.

Scripts:
- `score.py`: `prop65_retailers`, `limits` and `label_daily`, with flags in the output.
- `products.js`: short warnings ("Prop 65 - Reproductive harm", "Cancer - www.P65Warnings.ca.gov") are recognized.
- New frozen run and tests: calcium + magnesium.

## 1.7.0 — 2026-12-26

The frozen creatine, L-theanine and omega-3 tops don't change. In vitamin D3 Nature Made is 3rd, ahead of California Gold Nutrition, Doctor's Best enters the top 10.

Scoring:
- Brand: independent tests of a brand's other products count by the share of failures, not by the fact of one. `lab_tests` holds how many products labs picked and how many failed; the result is from -30 to +15 points against the usual failure rate of about 20 %, and small samples count for less. Before, a brand with 1 failure in 14 lost as much as a brand that failed everything, and brands tested more often were punished for it.
- A single failure without a report card costs 20 points instead of 30.

Rules:
- ConsumerLab's free brand report cards are a source for `lab_tests`; products approved in its paid certification program don't count.
- "Not checked" for failed tests of a finalist is searched and filled before the output.

Data:
- The frozen vitamin D3 run now has the lab records of eight brands. It had missed the Consumer Reports fish oil failures of California Gold Nutrition and Nature Made.

## 1.6.0 — 2026-12-26

The frozen creatine, L-theanine and omega-3 tops don't change. In vitamin D3 the leader is 21st Century again; California Gold Nutrition is 3rd.

Scoring:
- A one-lot report ordered by the seller or the brand (iTested, a COA found by lot number) with an outside lab, lot, content and heavy metals is level B, not A as in 1.5.0: its numbers are open, but the tested lot was chosen by the seller and there is no ongoing control. It no longer switches the weights for the whole category.
- The Price score is counted from the lowest regular price, so one product's sale doesn't lower all the others.
- A brand with 10 points or fewer in the top 10 is flagged, named in cons and never recommended.

Rules:
- A Class II recall for wrong content or labeling of the same substance is named in cons, without a penalty.
- A US top collected on a regional site also searches the US version: it has US-only listings (HTTP 451 on the regional site).
- A brand's own list of products with Prop 65 warnings is checked first.

Scripts:
- `reviews.js`: neutral and good taste is no longer counted as a complaint; examples of taste complaints are kept.

## 1.5.0 — 2026-12-26

After a test run on vitamin D3. The frozen creatine, L-theanine and omega-3 tops don't change. In vitamin D3 the new rules move California Gold Nutrition from 4th place to 1st (iTested) and put NatureWise ahead of Nature Made (receipt notice).

Rules:
- An iTested report is level A if it shows an outside lab, the lot, the measured content and heavy metals; otherwise C. The output says that iTested is iHerb's own program. Before, the definitions of A and C contradicted each other.
- Discontinuation is checked on the brand site before scoring: iHerb showed Vitacost D3 as "In stock" while the brand was discontinuing it.
- Certification registries are searched before the shortlist, by every spelling of the substance and by brand, through all result pages.
- A Prop 65 notice about a receipt, packaging or an accessory no longer lowers the Brand score.
- New preset: vitamin D3.

Scripts:
- `products.js` collects links to iTested reports (`itested`, flag `iT`).
- `score.py` no longer ends in a traceback when its output is cut with `head`.
- New frozen run and tests: vitamin D3.

## 1.4.0 — 2026-12-25

After a second test run on omega-3. The frozen creatine, L-theanine and omega-3 tops don't change; with measured oxidation filled in, DaVinci drops from 6th to 8th in omega-3.

Scoring:
- Oils: `totox` from the latest lot report. Above 15 (IFOS limit 19.5) Quality loses 10 points.
- A near tie is a gap under 1.5 points (was 0.5). Scores don't change.

Rules:
- Prices: `price_date` for every product. A price from a copy older than 14 days is confirmed on the page of another package size; the script flags old and undated prices in the top 12.
- `public_coa`: a link to IFOS or NSF reports of the scored product no longer counts in Brand, it's already in Quality.
- Consumer Reports verdicts count as level C, like ConsumerLab and Labdoor.
- Vitamin E in an oil is an antioxidant unless the product name promises it.
- Test fixtures are never a source of brand or product data.

Fixes in `registries.js`:
- IFOS: the brand list says COMPLETE or STILL LOADING, and scrolling stops by itself. Before, a list of 264 of 447 brands looked finished.
- FDA and California AG: a page that didn't load gives NOT CHECKED instead of 0.

## 1.3.2 — 2026-12-25

The scoring doesn't change.

- A new or empty Notion note takes its columns and labels from the user's finished notes, so all notes look alike.
- `notion_brands.py` stops on an unknown value in the FDA and certificate fields too. 1.3.1 did it only for the failed test and Prop 65 fields.

## 1.3.1 — 2026-12-25

The scoring doesn't change.

- The whole repository is in English: description, Notion template, labels, brand database fields, fixtures. A test keeps it that way. The skill still answers in the user's language, and an existing note keeps its own headings.
- `notion_brands.py`: English property names by default; `--map map.json` for a database in another language. It stops on unknown properties or values instead of skipping them silently.
- A price of the chosen region is no longer marked "≈".

## 1.3.0 — 2026-12-25

The frozen creatine, L-theanine and omega-3 tops don't change.

- Everything is counted by the active substance from Supplement Facts: price, dose and units per dose. Products that don't state its amount are excluded.
- iHerb region as a parameter: prices, currency and stock of one region, never mixed or converted. Default US.
- New scenario: a top of the user's own list or of one brand.
- `products.js` returns the page's price, currency and availability.

## 1.2.0 — 2026-12-25

After a test run on omega-3. Only the few-reviews rule moves places in the earlier tops: in creatine BPN leads instead of BUBS Naturals (21 reviews) and MegaFood (13 reviews) drops from 2nd to 4th; in L-theanine Source Naturals (16 reviews) drops from 4th to 5th.

Fixes:
- Price per amount of the active substance (`form: "by_amount"`): 1,035 mg at "$ per 1 g" is no longer a dose that doesn't fit.
- `products.js`: "within Proposition 65 limits" is no longer taken for a Prop 65 warning.
- NSF registry: listings.nsf.org instead of info.nsf.org, which no longer opens. New: search in the IFOS registry.
- `catalog.js`: format, flavors and extra exclusions are set per category; softgels are no longer dropped by default.
- `catalog.js`: site search for products missing from the category.
- `reviews.js`: normal properties of the substance, negations ("no strange smell") and pinned old reviews are no longer counted as complaints.
- Evidence levels spelled out for category certification programs: the product itself — A, raw material only — at most C.

New rules:
- One product — one row, in its largest package; gelatin, coating and flavor don't make a new product.
- Units per dose: one or two — full score, three — less, four or more — none. Powder isn't affected.
- "My pick" is explained when it isn't first place.
- Few reviews (under 50) lower the Reviews score: at most 4.5 points of the total, fading to zero at 50.
- Consumer Reports among the independent sources.
- Omega-3 preset; presets now have "Category specifics", and a new category always gets its own row.

## 1.1.0 — 2026-12-13

- Releases are built automatically: a new version section at the top of this changelog, pushed to `main`, runs the tests, creates the tag and release, packs the skill and attaches `iherb-best-supplements.skill`.
- New section "Maintaining this skill" in `SKILL.md`: the repository is the source of truth; changes are tested, pushed and released from it.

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
