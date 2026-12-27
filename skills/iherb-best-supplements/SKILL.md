---
name: "iherb-best-supplements"
description: "Ranks the best supplements of an iHerb category (top-10 by one method: purity tests, Prop 65, brand checks, price per dose of the active substance, reviews) with a Notion note; also checks an existing top, compares it with a past note and updates prices in a shortlist. Use when asked, in any language, to pick the best supplement on iHerb, make or update a shortlist, rank given products or compare brands."
---

# Top-10 supplements of an iHerb category

Version: 1.8.3

**Language.** Everything the user sees — chat, document, Notion note, pros and cons, exclusion reasons — is in the user's language: translate the quoted labels and the Notion template, keep the structure. An existing note with its own headings and labels keeps them word for word. For a new or empty note take the columns, labels and their order from one or two finished notes of the same kind in the user's Notion (same database or parent page) and add the lines the template requires in the same style; translate the template only if there are none. Property names of the brand database may be in any language (`--map`, `references/brand-checks.md`). Text in this repository is English only.

Files (read each when you reach its stage):
- `references/presets.md` — category presets and how to build a new one.
- `references/iherb-access.md` — opening the catalog, product pages, reviews and brand sites; which price to take; Prop 65 in other shops.
- `references/brand-checks.md` — brand checks field by field; the brand database in Notion.
- `references/scoring.md` — scoring formulas.
- `references/scenarios.md`, `references/maintenance.md` — other requests; changing the skill.
- `scripts/score.py` — all scoring; the input format is in its header. `scripts/notion_brands.py` — Notion brand database rows → the `brands` section of `data.json`.
- `scripts/browser/*.js` — `catalog.js`, `products.js`, `reviews.js` (1–3★), `registries.js` (California AG Prop 65 notices, FDA letters, NSF, IFOS). Pass the file text to `javascript_tool` as is; usage is in each header. Don't rewrite these parsers: they already handle false matches, timeouts and hidden output.

## Parameters
Take them from the user's request; anything unspecified uses the default. Don't ask questions if the category is clear; list your parameter decisions at the start of the reply.

| Parameter | Default |
| --- | --- |
| Category and iHerb category link | from the request; find the link yourself |
| Main form of the substance | the best-studied form; explain the choice. Other forms go to exclusions |
| Format | the most typical for the category (powder / capsules / tablets) |
| Price comparison unit | $ per typical single dose; if the category has no one exact dose (omega-3, protein) — $ per a round amount of the active substance (`form: "by_amount"`) |
| Reference raw material | patented, research-backed raw material if one exists (Creapure®, Suntheanine®, PurCaf® …) |
| Do not consider | nothing unless the user says so |
| iHerb region | US. If the user names another country or gives regional links (am.iherb.com), use that region: its prices, currency and stock |
| Prices | the region's version of iHerb and its currency, with the date; US — USD. All prices of one top come from one region and aren't converted |
| Notion page | find the user's note for this category (e.g. a supplements database or page) if Notion is connected |
| Brand database | the "Supplement Brands" database in Notion, if the user has one (`references/brand-checks.md`) |
| Output | document (Docs) + Notion note; for a test run — chat only |

**Presets** (creatine, caffeine, L-theanine, omega-3, vitamin D3, calcium + magnesium, zinc, guarana) are in `references/presets.md`: read it before Stage 1. For any other category build the same row by the rules there; never borrow another category's row.

## Default rules
These are the defaults the skill was built with; the user can override any of them in the request (e.g. "ignore Prop 65", "I am drug-tested").
1. **Prop 65** is checked for the specific product in two places: its iHerb page and its page on the brand's official site (how to search — `references/iherb-access.md`).
   - A warning in at least one of them: the product may enter the top, but only below every product without Prop 65, whatever its score (among themselves by score). If 10 products without Prop 65 exist, it goes to "Passed the filter but didn't make it". Its row carries "⚠ Prop 65: {substance}, {where: iHerb / brand site}".
   - A warning only on a flavored variant (the top uses the unflavored one), on other products of the brand, or a general site-wide notice doesn't demote the product: name it in cons / the Prop 65 line.
   - No product page on the brand site: not demoted, "not checked on the brand site: no product page", add to manual review.
   - A warning on only one package size (1 kg has it, 300 g doesn't): use the size without it, price by that size even if it costs more per dose, and mention it in cons.
   - **Other shops** are checked only for the first 5 and for every product you recommend: one web search per product (`references/iherb-access.md`), shops go into `prop65_retailers`. iHerb and the brand site can both be silent: NOW Calcium & Magnesium had no warning there in December 2026, while Amazon and VitaminLife named lead. A shop's warning doesn't move the product (it may be old or over-cautious) but is named in cons and in the Prop 65 line. One shop — a recommendation names the warning in the same sentence.
   - **Never recommended** (not in "Best quality", "Best value", "Best alternative" or "My pick"): products with a warning on iHerb or the brand site, or in two or more other shops.
   - A warning is not a measured amount: the amount is unknown unless a lab published it. Nothing found in other shops — "no warning found in other shops", never "no lead".
2. The user is assumed not to be drug-tested: independent tests for purity, content and heavy metals matter more than anti-doping certificates. Informed Choice / Informed Sport test for banned substances, not purity. If the user says they are tested in sport, keep the scoring but name anti-doping certificates first in pros and recommend only products that have one.
3. **Only a pure single-ingredient unflavored product.** If the user asks for a combination (calcium + magnesium), "pure" means exactly these actives.
   - Flavored versions are the same product, not the top's version (fine where the preset says flavor is normal).
   - Excluded: gummies, alternative forms and blends, including products "pure" by name whose Supplement Facts list a second active (inositol, glycine, a vitamin, tea extract). Vitamin E in an oil is an antioxidant, not a second active, even with a % DV (Carlson Super Omega-3 Gems — 89 %), as long as the name doesn't promise it ("Omega-3 Plus Vitamin E" is a blend); 100 % DV or more per serving goes into cons.
   - An alternative form is a different compound (HCl instead of monohydrate, another salt, DL- instead of L-) or modified release / delivery (sustained, XR, SR, microencapsulated, liposomal, "enhanced absorption" via a delivery technology).
   - Format is not form: capsule, veggie capsule and a softgel with a plain fill (substance in vegetable oil) are one format, "capsules". Tablets, powder, chewables and liquids are other formats. Stick packs and sachets of the same powder are a package size, used for price only if cheaper than the tub.
   - Micronized (finer milling) is the same form but a separate brand version.
   - The same substance from another source (caffeine from coffee beans or tea, synthetic, fermented) is the same form; the source counts only via reference raw material and in pros/cons.
4. **Everything is counted by the active substance** from Supplement Facts — price, dose and units per dose — never by the weight of the capsule, salt, oil or extract. Magnesium: elemental magnesium, not magnesium glycinate; fish oil: EPA+DHA, not oil; an extract: its standardized active, not the extract. Two products cost the same and one has 40 % less active substance — the other is the better value. The label doesn't state the amount of the active (only a blend, a salt without the elemental amount, an unstandardized extract) — exclude the product: "amount of the active substance not stated". Low concentration gets no penalty of its own: it already costs points in price and units per dose.
5. **Safe dose.** If the active has an adult upper limit (NIH ODS fact sheet or another official source; look it up, don't recall it), compare the full label serving with it: `limits` and `label_daily` in `data.json`. Above the limit — say so in cons with a number of units that stays under it. Say what the limit covers: magnesium 350 mg is for supplements only, zinc 40 mg includes food. It's not scored: the user can take less than the label says. Comparisons and advice use a dose under the limit.
6. **Every product you name as an option gets the same checks**, also outside the top: a near variant, an answer to "is there anything better", a follow-up question. Before recommending it check discontinuation on the brand site, stock in the region, Supplement Facts and Prop 65 (iHerb, brand site, other shops). Not checked — say so next to the product. In December 2026 Nature Made Calcium Magnesium Zinc was advised outside the top, and its brand page already said "Discontinued".

## Stage 1. Catalog
- Collect every listing in the category: brand, name, form, size, price, rating, labeled review count, link. Pages 2+ in the browser (method — `references/iherb-access.md`), iHerb search as a supplement. State how many of N listings were reviewed and how; if not all, say so.
- The work is long and the browser may disconnect mid-run. After each stage save what you collected to the working folder (catalog, product data, `data.json`) so you can resume where it broke instead of starting over.
- Unreviewed listings may be left unloaded if they certainly won't reach the top 10: e.g. all are level D with no certificates and no reference raw material, and a script run shows even the cheapest of them below 10th place. Say so in the output with that justification.
- **One product — one row, no duplicates.** Package size, gelatin type (bovine / fish), coating and flavor don't make a new product: same brand, same substance, same amount per unit = the same product. Take the largest package in stock on the region's iHerb, even if a smaller one is cheaper per dose (then say so in pros/cons); exception — rule 1: a package without a Prop 65 warning beats a larger one with it. Give such listings the same `product` value in `data.json`: the script keeps one and prints the rest.
- A category page can miss products that iHerb sells. After the catalog run `ihCatalog.search` with the substance and with names from independent rankings and registries (Labdoor, the category's certification program, NSF), and add what's missing.
- Different strengths or raw materials of one brand (100 and 200 mg; regular and reference raw material) are different brand versions: each gets its own score, the best one sets the brand's place.

## Stage 2. Filter
**Discontinuation** is checked on the brand site, not only on iHerb, and before scoring: "discontinued", "being discontinued", "while supplies last" on the brand's product page excludes the product even if iHerb shows "In stock". Check the first 15 of `--shortlist` and the cheapest product (it sets Pmin for everyone), then rerun the shortlist if something dropped out. No page on the brand site — not excluded, say so.
Exclude other forms and formats, blends (check the Supplement Facts of every candidate, not just the name — rule 3), gummies, brands from "Do not consider", discontinued products and products out of stock on the region's iHerb. Each exclusion gets a one-line reason; "out of stock" is a separate group, since it may be temporary. Products with Prop 65 are not excluded: they pass with `prop65: true` and go to the end of the top (rule 1).
Rating floor: a product rated below 4.0 with 100+ reviews is excluded — on iHerb the typical rating is 4.6–4.8, so hundreds of buyers giving less is mass dissatisfaction, not noise. Below 100 reviews there's no floor: a few ratings are too random (the Bayesian rating handles them). `score.py` applies the floor itself and prints who it excluded; list them in exclusions with the rating and review count.

## Stage 3. Data
- **Product (iHerb):** exact name, size, price and regular price during a sale (which to take — `references/iherb-access.md`), unit count, amount per unit, rating, review count, Supplement Facts, other ingredients, raw material, testing claims, Prop 65. Don't compute price per dose or dose fit yourself — pass `price`, `units`, `unit_amount`, `dose`, `form` to the script.
- **Review count** — only a labeled one: "Based on N ratings", "N ratings" or "N Reviews" next to the rating (including the `title` of `.rating-count` in the catalog). Never "N sold in 30 days" or bare numbers. Try to take all products from one source on one date; if impossible (some pages are cached copies), give the date range.
- **Date first listed on iHerb** — "First available" on the product page, in `first_available` (YYYY-MM). The script flags products with fewer than 50 reviews or listed under a year, and fewer than 50 reviews also lower the score a little; still, a certificate can lift such a product to the top before buyers have had time to find problems.
- **Negative reviews** — finalists only (places 1–12 after the first full scoring): read at least the 20 latest 1–3★ reviews with `reviews.js` (how to open — `references/iherb-access.md`). The goal is what goes wrong with this particular product, not a second rating. Pass to the script:
  - `low_reviews_total` — how many 1–3★ reviews exist (`reviews.js` prints "low total"), `low_reviews_read` — how many you read. An unusually high share is flagged, not scored (the rating already counts).
  - `complaint_themes` — themes CONFIRMED by reading, with the number of reviews. Keywords produce false matches ("weigh" in "weight training", "reduces palpitations" under side effects), so count only reviews that really say it. Serious themes: `fake` (counterfeit, different packaging), `foreign` (particles, insects, hair), `spoiled` (expired, mould, bad smell), `seal` (broken or missing seal, leaking), `underfill` (less than stated, weighed). Minor: `side` (side effects beyond those normal for the substance), `taste`, `noeffect`, `other`. Leave out the substance's normal properties (the preset) — they're not product defects; list them in the methodology.
  - A serious theme with 5+ reviews is flagged MANUAL REVIEW: show the user the examples and ask whether to keep the product in the top.
  - A single serious complaint (e.g. a weighed underfill at the leader) isn't penalized but goes into the output and cons.
  - Couldn't open the reviews — no themes, and the flag "reviews not read". Products outside the top 12 aren't read and get no flag.
- **Brand site:** Prop 65 (rule 1), testing and manufacturing claims.
- **Independent sources:** ConsumerLab (free news pages list the tested and approved products), Labdoor, Consumer Reports, SuppCo, Clean Label Project, NOW Foods tests, Informed Sport / NSF / USP registries, plus the program and tests from the preset's "Category specifics". Search both ways: "{brand} {substance} test" and "{substance} test failed". A failure reported only second-hand (forum, blog, retelling) isn't scored: name it in the output with its source.
- **Registries before the shortlist:** look up the category in the certification registries (USP, NSF, the preset's program) before `--shortlist`: a level B product entered as D can miss the finalists. Search every spelling of the substance ("vitamin D", "D3", "cholecalciferol") and then each candidate brand and its legal name, through all result pages (`references/brand-checks.md`). Hyphens and word order matter too: "calcium magnesium" missed Thorne, "Calcium-Magnesium" found it.
- **Brand:** first `python3 scripts/score.py data.json --shortlist 15`, then a full check of the 15 finalists per `references/brand-checks.md`. First pull records from the Notion brand database (`scripts/notion_brands.py rows.json --merge data.json`) and check only brands missing there or whose record is older than 180 days. For the first 5 brands check FDA letters and the GMP registry again even if the record is fresh, and name every difference from the database. Check the penalty fields (FDA, failed test, brand Prop 65) before reading reviews: they usually shift more places, and reviews are read only for the final finalists.
- **Evidence levels per product:**
  - A — an independent lab with published numbers for this product (including a Labdoor page with measured content and heavy metals);
  - A also covers a category certification program that publishes numbers per lot (IFOS for fish oil): the registry lists this exact product and at least one lot that hasn't expired, with a report. The date in the registry is the lot's expiry, not the test date — don't put it in `test_year`. A certificate of the raw material or its supplier only (KD-Pür®, vivoMega®, Golden Omega®) isn't a test of the product: at most C, and say so. The program's logo without a registry entry is a bare badge — D;
  - B — a current independent certificate that verifies content and contaminants (NSF Certified for Sport, NSF Contents Certified, USP Verified);
  - B also covers a lot report ordered by the seller or the brand — iTested, or a COA found by lot number on the brand site — if the report itself was opened and shows all four: the name of an outside lab, the lot number, the measured content of the active and heavy metals. Its numbers are open, but the tested lot was chosen by the party that sells it and there is no ongoing control, so it isn't A, and it doesn't keep the base weights (stage 4). Set `test_year`; say in the pros who ordered it and that it covers one lot. iTested is iHerb's own program. Any of the four missing, or the lab is the brand's own — C. Only a lookup form, no report opened — nothing for the product (D), at most `public_coa` for the brand;
  - C — verifiable data without independent numbers for the product: a published COA of this product or batch (CheckMySupps, an iTested report that misses something required for B — the report itself, not an "iTested" or "Coming Soon" badge); a public "pass" / "Approved" / "met all standards" verdict from ConsumerLab, Labdoor or Consumer Reports for this product (numbers paywalled; give the test year and the exact name of the tested version); a group independent test with a public "all passed" result without per-product breakdown (e.g. SuppCo) — flagged "group figures"; a named third-party lab or program without results; only an anti-doping certificate (Informed Choice / Informed Sport);
  - D — nothing, or only bare badges and phrases without a named lab or documents ("Lab Tested", "Third Party Tested", "Tested for Purity & Potency", "GMP", "cGMP Facility").
  A badge on the page doesn't raise the level; a document does. Inclusion in a review with an unknown result (the product is on ConsumerLab's tested list but the verdict is paywalled) gives no level — it's only a mention in pros. If a review reports a failure without naming the product, every brand in that review keeps `failed_independent_test` null with the reason "result paywalled". Reference raw material doesn't raise the level: it counts in Composition. For a one-off test (ConsumerLab, Labdoor, Consumer Reports, SuppCo, batch COA) set `test_year`: older than 3 years — flag "outdated"; older than 5 years — the script drops it to D itself. For current NSF / USP certificates give no year, but check in the registry that the certificate exists now and covers the same package size sold on iHerb (one brand can have separate records for 450 g and 500 g).
- **Oxidation (oils only):** `totox` — rules in `references/presets.md`.
- **Reference raw material** (`reference_raw`) = true only if the label or Supplement Facts name the raw material so it unambiguously maps to the reference manufacturer: Suntheanine® / Taiyo; Creapure® or Creavitalis® / AlzChem (both brands come from one AlzChem plant in Germany); PurCaf®. Similar names ("Sun Theanine®", "L-Theanine from green tea", "German creatine") without such a statement — false, and add to manual review.
- **Excipients** (`clean_excipients` = true): only the capsule shell and at most two simple fillers / anti-caking agents (rice flour, tapioca powder, MCC, silicon dioxide, cellulose). Excipients that the preset names as normal for the category don't count either. Otherwise magnesium stearate, stearic acid, "vegetable stearate", disintegrants (croscarmellose, sodium starch glycolate), phosphates and calcium carbonate as filler, coating, colors, added amino acids and salts (leucine, calcium laurate) — false. Softgel oil counts as one filler. Powder with no additives — true.
- **Dose fit** is computed by the script from `units`, `unit_amount`, `dose`, `form` (`references/scoring.md`). When the dose can't be made from whole units ("over"), say in the note how many units the price covers ("$0.49 for 2 caps").
- **Honesty:** don't carry certificates and tests between versions (regular → Micronized, regular → reference raw material, 150 mg → 200 mg); don't retell paywalled numbers; call group results without breakdown what they are; a high rating with < 100 reviews is not a strength; in a US top a price that isn't from the US version gets "≈"; every fact has a link.

## Stage 4. Scoring (script `scripts/score.py`)
Put the data of products that passed the filter into JSON per the script header and run `python3 scripts/score.py data.json` (first pass with `--shortlist 15`). Don't recompute scores by hand, write your own scoring code or adjust places manually: category specifics go to pros and cons. The formulas are in `references/scoring.md`: read it to write the Methodology section, to explain an order or to change the scoring.
- Weights (quality / brand / composition / price / reviews) are 40/15/15/15/15, or 25/20/20/20/15 if no product without Prop 65 has level A or a current NSF / USP certificate (level B without `test_year`) — then say so in the output.
- One brand — one place, set by its best version; the others share its row with their own scores.

Every flag the script prints goes into the output or is resolved before it: "check and rescore" flags (unchecked penalties, stale brand checks, old prices) come first. Beyond what the script says:
- **Near tie** — name both, don't present one as clearly better.
- **Weak brand** (10 points or fewer in the top 10) — in cons "nothing verifiable about the brand"; never recommended, like rule 1.
- **Price dates** — confirm on another size's page (`references/iherb-access.md`); what stays old is named with its date.
- **High oxidation** — in cons with the number and the limit. **Test age** — in pros with the year.
- **New product or few reviews in the top 3** — name the nearest alternative with a long review history. "New" is under a year on iHerb; a product listed for years with under 50 reviews isn't new: say "few reviews".
- **Composition doesn't separate** — say that raw material and excipients are the same for all and only dose fit counts there.
- **Small top** (fewer than 5 brands) — short output: the table, comments, exclusions and what is unchecked. Skip "top 3 of N" conclusions and the comparison of 1–3★ shares with the median; say how many products passed.
- **Quality barely distinguishable** — say plainly that verified product data is nearly absent and the order is driven by brand and price, and name who has better data.
- `--compare "A" "B"` breaks down the difference between two brands by criterion — use it to explain the order and to compare with a past note.

## Stage 5. Output
1. A document (Docs) titled "Top 10 {category} on iHerb ({month year})" — except in a test run: short conclusion; top-10 table with scores; a comment on each; brand table (age, line certificates, GMP in registry, manufacturer, COA, FDA, Prop 65 — each with a link, score, flags, check date); passed the filter but didn't make it; excluded with reasons; full list of what was reviewed; methodology and sources; what remains unchecked.
   After the top, add **near variants** if the category has them: up to 3 products with one or two extra actives (zinc, D3) that beat the top on price or evidence, unscored, checked by rule 6. If the product is a combination, add one line on the price of buying the actives separately at the same dose.
2. A Notion note in a markdown code block, in the user's table format (keep this structure, labels in the user's language):

```markdown
## {Category}: shortlist of the best supplements (iHerb)

| # | Supplement | Raw material | Price | $ / {dose} | Pros | Cons |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | [**Brand, product, strength × largest package**](https://www.iherb.com/pr/...)<br>[Second version](https://www.iherb.com/pr/...) | ... | $X<br>$X2 | $Y<br>$Y2 | ... | ... |

**Best quality:** ... (rule 1)
**Best value:** ... (rule 1)
**Best alternative:** ... (rule 1)
**Independent tests:** ... (with the year)
**Prop 65:** ... (checked on iHerb and brand sites; other shops for the first 5 and the picks)
**Didn't make it:** ... (with reasons; near ties at 10th place go here)
**My pick:** ... (rule 1) — the reason in one sentence.
**Prices as of:** {date}, {region} version of iHerb{; sales: …}.
```

"(rule 1)" — never a product that rule 1 doesn't let you recommend. Products with Prop 65 are the last table rows, with "⚠ Prop 65: …" as the first item in "Cons". For finalists whose reviews were read, end "Cons" with a complaints line: "Complaints: {theme} ({N}), …; 1–3★ share {X} %" — only themes confirmed by reading (serious ones first), the share only if flagged HIGH, plus a single serious complaint if there was one (e.g. "Complaints: clumps (4); single report — 366 g instead of 450"). Nothing confirmed — no line. Normal properties of the substance don't go into this line. Mark a sale price "(−N %)". In the "Prices as of" line name the region the prices come from; for a region other than US use its currency in the price columns too. Write labels in full, plain words: "Also contains zinc and vitamin D3", not "Add.: Zn". "⚠" is only for risks (Prop 65 and the like), never for a neutral difference such as an extra active. Links stay www.iherb.com. Links only https://www.iherb.com/pr/..., opened or found in iHerb results; the largest size; versions of one brand in one row separated by <br>, the best-scoring first and bold. If the Notion page found uses a different table format, keep its columns instead of this template.
3. If there's a Notion page: offer to replace its shortlist section, update the brand database (`references/brand-checks.md`) and attach this run's `data.json` as `data-YYYY-MM-DD.json` at the end of the shortlist section. The saved `data.json` is what makes a quick price update possible without a full run. Don't touch other sections; write nothing without the user's consent.
4. If your pick isn't the product in first place, add the reason to its line and say so plainly wherever you recommend it (chat, document, note): what the score counts in favor of the leader (`--compare`) and what it doesn't count that made you choose another. The table and the advice must never disagree silently.
5. In chat: the leader, the best value, the main caveats (robustness, near ties, sales, quality distinguishability), the manual-review list with links.

## Stage 6 (on request). Usage note
Check each claim against professional society positions (e.g. ISSN) and systematic reviews: confirmed / disputed / not supported, with a source. If the PubMed connector is connected, find these there (`search_articles` with a few key terms, e.g. "creatine position stand", "L-theanine systematic review"; prefer position stands, systematic reviews and meta-analyses, newest first) and cite each by PMID with a link; otherwise use web search. Propose corrected text in the same structure; give the upper safe daily dose and main contraindications if the sources have them.

## Stage 7. Self-check
Verify the script input against sources (never `scripts/fixtures/`: frozen test data):
- **Product:** Supplement Facts without a second active; units and active substance per unit; excipients; evidence level and test year (no C for a bare badge); nothing carried between versions; no two rows for one product.
- **Price:** no promo codes or in-cart discounts, the regular price during a sale, one region and currency for all.
- **Reviews:** labeled count; themes only from reviews read and confirmed, without the substance's normal properties.
- **Brand:** every field from a primary source, no null in penalty fields for the top 12, no product certificate counted in both Quality and Brand.
- **Prop 65 and rule 6:** both places for every top product, other shops for the first 5 and the recommended ones; every product named as an option checked.
- **Output:** your pick is explained if it isn't first; links open. Fewer than 10 passed the filter — say so, don't pad with weak listings.

## Other requests
Read `references/scenarios.md` before starting any of these: review an existing top; compare a new run with a past note; Prop 65 across several tops; a top of the user's own list or of one brand; a candidate for the top; a quick update of prices and stock.
To change or improve this skill, read `references/maintenance.md` (and check the result against `references/regression-cases.md`): the source of truth is https://github.com/MainMask/iherb-best-supplements, not the installed copy.
