---
name: "iherb-best-supplements"
description: "Ranks the best supplements of an iHerb category (top-10 by one method: purity tests, Prop 65, brand checks, price per dose of the active substance, reviews) with a Notion note; also checks an existing top, compares it with a past note and updates prices in a shortlist. Use when asked, in any language, to pick the best supplement on iHerb, make or update a shortlist, rank given products or compare brands."
---

# Top-10 supplements of an iHerb category

Version: 2.1.1

**Language.** Everything the user sees — chat, document, Notion note, pros, cons, exclusion reasons — is in the user's language: translate the quoted labels and the Notion template, keep the structure. An existing note keeps its own headings and labels word for word. For a new or empty note copy the columns, labels and order of one or two finished notes from the same Notion database; translate the template only if there are none. Text in this repository is English only.

Files (read each when you reach its stage):
- `references/presets.md` — category presets and how to build a new one.
- `references/iherb-access.md` — catalog, product pages, prices, reviews, brand sites, Prop 65 in other shops.
- `references/brand-checks.md` — brand checks field by field; the brand database in Notion.
- `references/scoring.md` — formulas.
- `references/scenarios.md`, `references/maintenance.md` — other requests; changing the skill.
- `scripts/score.py` — all scoring; input format in its header. `scripts/notion_brands.py` — Notion brand rows → the `brands` section of `data.json`.
- `scripts/browser/*.js` — `catalog.js`, `products.js`, `reviews.js`, `registries.js`. Pass the file text to `javascript_tool` as is; usage is in each header. Don't rewrite the parsers: they already handle false matches, timeouts and hidden output.

## Parameters
Take them from the request; the rest are defaults. Don't ask if the category is clear; list your parameter decisions at the start of the reply. The user's decisions beat the preset and the default rules.

| Parameter | Default |
| --- | --- |
| Category and link | from the request; find the link yourself |
| Main form of the substance | the best-studied one; explain the choice. Other forms go to exclusions |
| Format | the most typical for the category |
| Price unit | $ per typical single dose; no one exact dose — $ per a round amount of the active substance (`form: "by_amount"`) |
| Reference raw material | patented, research-backed raw material if one exists |
| Do not consider | nothing |
| Region, currency | US, USD. Another country or regional links — that region's prices, currency and stock. One top — one region, nothing converted |
| Notion page | the user's note for this category, if Notion is connected |
| Brand database | "Supplement Brands" in Notion, if the user has one |
| Output | document (Docs) + Notion note; a test run — chat only |

**Presets** are in `references/presets.md`: read it before Stage 1. No row for the category — build one by the rules there; never borrow another category's row.

## Default rules
1. **Prop 65** is checked for the specific product on its iHerb page and on its page on the brand's site.
   - A warning in either place: the product may enter the top, but only below every product without one. 10 products without a warning exist — it goes to "Passed the filter but didn't make it". Its row carries "⚠ Prop 65: {substance}, {where}".
   - A warning only on a flavored variant, on other products of the brand, or a general site-wide notice doesn't demote the product: name it in cons.
   - A warning on only one package size: use the size without it, price by that size, say so in cons.
   - No product page on the brand site: not demoted, "not checked on the brand site", add to manual review.
   - **Other shops:** one web search per product, only for the first 5 and every product you recommend; shops go into `prop65_retailers`. Such a warning doesn't move the product but is named in cons and in the Prop 65 line. One shop — a recommendation names it in the same sentence.
   - **Never recommended** (not in "Best quality", "Best value", "Best alternative" or "My pick"): a warning on iHerb or the brand site, or in two or more other shops.
   - A warning is not a measured amount. Nothing found — "no warning found in other shops", never "no lead".
2. The user is assumed not to be drug-tested: tests for purity, content and heavy metals matter more than anti-doping certificates. If they say they are tested, keep the scoring, name anti-doping certificates first in pros and recommend only products that have one.
3. **Only a pure single-ingredient unflavored product.** If the user asks for a combination, "pure" means exactly those actives.
   - Excluded: gummies, alternative forms, and blends — also products "pure" by name whose Supplement Facts list a second active. An antioxidant or carrier in an oil is not a second active unless the name promises it; 100 % DV or more per serving goes into cons.
   - An alternative form is a different compound (another salt, DL- instead of L-) or modified release / delivery (sustained, liposomal, "enhanced absorption").
   - Format is not form: capsules and plain softgels are one format; tablets, powder, chewables, liquids are others. Stick packs are a package size. Micronized is the same form but a separate version.
   - The same substance from another source is the same form.
4. **Everything is counted by the active substance** from Supplement Facts — price, dose, units per dose — never by the weight of the capsule, salt, oil or extract. The label doesn't state its amount — exclude: "amount of the active substance not stated".
5. **Safe dose.** If there is an official adult upper limit (look it up, don't recall it), compare the full label serving with it: `limits` and `label_daily` in `data.json`. Above it — say so in cons with a number of units that stays under. Say what the limit covers (supplements only, or food too). Not scored. Advice uses a dose under the limit.
6. **Every product you name as an option gets the same checks**, also outside the top and in follow-up answers: discontinuation on the brand site, stock in the region, Supplement Facts, Prop 65. Not checked — say so next to it.

## Stage 1. Catalog
- Collect every listing in the category: brand, name, form, size, price, rating, labeled review count, link. A category page can miss products: also run `ihCatalog.search` with the substance and with names from registries and independent rankings. State how many of N listings were reviewed and how. Listings that certainly can't reach the top 10 may stay unloaded: say so and why.
- Save what you collected to the working folder after each stage: the browser may disconnect.
- **One product — one row.** Package size, gelatin type, coating and flavor don't make a new product: give such listings the same `product` value and take the largest package in stock, even if a smaller one is cheaper per dose (say so in pros/cons). Different strengths or raw materials of one brand are different versions: each gets its own score, the best one sets the brand's place.

## Stage 2. Filter
- Exclude other forms and formats, blends (check every candidate's Supplement Facts, not the name), gummies, "Do not consider", discontinued and out-of-stock products. One-line reason each; "out of stock" is a separate group.
- **Discontinuation** is checked on the brand site too, before scoring: for the first 15 of `--shortlist` and for the cheapest product, which sets the price scale. "Discontinued" or "while supplies last" excludes the product even if iHerb shows stock.
- `score.py` excludes products rated below 4.0 with 100+ reviews; list them with the rating.
- **Calcium and magnesium:** check that the stated amount can come from the salts named in Supplement Facts (citrate is at most 16 % magnesium, glycinate 14 %; one capsule holds about 1,100 mg of powder at most). It can't, and there is no certificate or test of the content — list it separately: "label amount doesn't fit the salt, ask the brand".

## Stage 3. Data
- **Product (iHerb):** name, size, price, regular price during a sale, units, active per unit, rating, review count, Supplement Facts, other ingredients, raw material, testing claims, Prop 65, "First available". Don't compute price per dose or dose fit yourself: the script does.
- **Review count** — only a labeled one ("Based on N ratings"), never "N sold in 30 days".
- **Registries before the shortlist:** look the substance up in USP, NSF and the preset's program under every spelling, then by candidate brand (`references/brand-checks.md`). A certified product entered as D can miss the finalists.
- **Independent tests:** ConsumerLab (free pages), Labdoor, Consumer Reports, SuppCo, Clean Label Project, the preset's program. Search "{brand} {substance} test" and "{substance} test failed". A failure known only second-hand isn't scored: name it with its source.
- **Brand:** run `python3 scripts/score.py data.json --shortlist 15`, then check the finalists by `references/brand-checks.md`, starting from the Notion database. For the first 5 brands check FDA letters and the GMP registry again even if the record is fresh; name every difference.
- **Negative reviews** — the first 5 places and every product you recommend, after the first full scoring: read the 20 latest 1–3★ reviews with `reviews.js`. Pass `low_reviews_total`, `low_reviews_read` and `complaint_themes` — only themes confirmed by reading, without the substance's normal properties. They aren't scored: they go to cons, a single serious one too. A serious theme with 5+ reports is flagged MANUAL REVIEW: show examples and ask whether to keep the product. Couldn't open the reviews — "reviews not read".
- **Evidence level of the product:**
  - **A** — an independent lab with published numbers for this product, or a program that publishes numbers per lot (IFOS) with at least one unexpired lot for this exact product. The registry date is the lot's expiry, not `test_year`.
  - **B** — a current certificate that verifies content and contaminants (NSF Certified for Sport, NSF Contents Certified, USP Verified). Also a lot report ordered by the seller or brand (iTested, a COA by lot number) if you opened it and it shows an outside lab's name, the lot, the measured content and heavy metals: set `test_year` and say who ordered it.
  - **C** — verifiable data without independent numbers: a published COA missing something from B; a public "pass" verdict with paywalled numbers; a group test without a per-product breakdown; an NSF / USP record for another package size of the same product; a named outside lab without results; a certificate of the raw material only; an anti-doping certificate only.
  - **D** — nothing, or bare badges ("Lab Tested", "GMP", a logo without a registry record, a lot lookup form when no report was opened).
  - A badge doesn't raise the level, a document does. Reference raw material doesn't either: it counts in Composition. Certificates and tests don't carry over between versions or package sizes. On a tested list with a hidden verdict — no level, only a mention. For one-off tests set `test_year`: over 3 years — flagged, over 5 — the script drops it to D. For NSF / USP check that the record exists now and covers the size sold on iHerb.
- **Reference raw material** (`reference_raw`) — true only if the label names it so that it maps to the manufacturer (Creapure®, Suntheanine®). Similar wording without that — false, manual review.
- **Excipients** (`clean_excipients`) — true: only the capsule shell and at most two simple fillers (rice flour, cellulose, silicon dioxide), softgel oil counting as one; what the preset calls normal doesn't count. Stearates, stearic acid, disintegrants, phosphates, coating, colors, added amino acids — false.
- **Honesty:** never fill gaps from memory, retell paywalled numbers or present group results as a product's own; every fact has a link; a price from another region gets "≈"; a high rating with under 100 reviews isn't a strength.

## Stage 4. Scoring
Put the products that passed the filter into JSON per the script header and run `python3 scripts/score.py data.json`. Don't recompute by hand, write your own scoring or move places. Weights: quality 40, brand, composition, price and reviews 15 each. One brand — one place; other versions share its row.

**Groups, not places.** Data on brands and products is rough, so the script prints groups of products within 3 points: they are equal. Say so, never present a group's first product as better than the rest by score, and explain any choice inside a group in words (evidence, dose, price). A group that goes past 10th place — name who was left out.

Every flag the script prints goes into the output or is resolved before it; "check and rescore" flags come first. In addition:
- **Weak brand** (10 points or fewer) — never recommended, like rule 1; in cons "almost nothing verifiable about the brand".
- **New product or few reviews in the top 3** — name the nearest alternative with a long history.
- **Quality barely distinguishable** — say that verified product data is nearly absent.
- **Small top** (fewer than 5 brands) — short output: table, comments, exclusions, what is unchecked.
- `--compare "A" "B"` breaks a difference down by criterion.

## Stage 5. Output
1. A document titled "Top 10 {category} on iHerb ({month year})" (not in a test run): conclusion; table with scores and groups; a comment on each; brand table with links; passed but didn't make it; excluded with reasons; methodology and sources; what remains unchecked. If the category has them, up to 3 **near variants** with one or two extra actives that beat the top on price or evidence, unscored, checked by rule 6. For a combination — the price of buying the actives separately.
   **Short list** (a top of 8 or more): right after the table name the 4–7 products worth choosing from, each with its own role — certified, cheapest, another raw material, another dose. Leave out a level D product if another one of the same raw material and dose has better evidence or a lower price: one line on what it duplicates. Nothing that rule 1 or "Weak brand" bars from recommendation. Places and scores of the top don't change. Before writing to Notion ask which one goes into the note, the short list or the full top.
2. A Notion note in a markdown code block:

```markdown
## {Category}: shortlist of the best supplements (iHerb)

| # | Supplement | Raw material | Price | $ / {dose} | Pros | Cons |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | [**Brand, product, strength × largest package**](https://www.iherb.com/pr/...)<br>[Second version](https://www.iherb.com/pr/...) | ... | $X<br>$X2 | $Y<br>$Y2 | ... | ... |

**Best quality:** ... (rule 1)
**Best value:** ... (rule 1)
**Best alternative:** ... (rule 1)
**Equal by score:** ... (the groups)
**Independent tests:** ... (with the year)
**Prop 65:** ... (iHerb and brand sites; other shops for the first 5 and the picks)
**Didn't make it:** ... (with reasons)
**My pick:** ... (rule 1) — the reason in one sentence.
**Prices as of:** {date}, {region} version of iHerb{; sales: …}.
```

   - "(rule 1)" — only products the rules let you recommend. Products with Prop 65 are the last rows, "⚠ Prop 65: …" first in cons; "⚠" is only for risks.
   - Cons end with "Complaints: {theme} ({N})" if any were confirmed; the 1–3★ share only if flagged HIGH.
   - A sale price is marked "(−N %)". Labels in full, plain words: "Also contains zinc", not "Add.: Zn".
   - Links are www.iherb.com/pr/..., opened or found in iHerb results. An existing page with another table format keeps its columns.
3. If there's a Notion page: offer to replace its shortlist section, update the brand database and attach `data.json` as `data-YYYY-MM-DD.json` (it makes a quick update possible). Write nothing without consent, touch no other sections.
4. If your pick isn't first, say why in its line and wherever you recommend it. The table and the advice must never disagree silently.
5. In chat: the first group, the short list, the best value, the main caveats, the manual-review list with links.

## Stage 6 (on request). Usage note
Check each claim against professional society positions and systematic reviews (PubMed connector if available, cite by PMID with a link): confirmed / disputed / not supported. Propose corrected text in the same structure, with the upper safe dose and main contraindications if the sources have them.

## Stage 7. Self-check
Against sources, never `scripts/fixtures/` (frozen test data):
- **Product:** no second active; active per unit, units, excipients and level are right; nothing carried between versions; no duplicates.
- **Price:** no promo codes or in-cart discounts, regular price during a sale, one region and currency.
- **Brand:** every field from a primary source, no null penalty fields for the first 12, no certificate counted in both Quality and Brand.
- **Prop 65 and rule 6** done for every product they cover.
- **Output:** groups named, the pick explained, links open. Fewer than 10 passed — say so, don't pad.

## Other requests
Read `references/scenarios.md` before: reviewing an existing top; comparing a run with a past note; Prop 65 across several tops; the user's own list or one brand; a candidate for the top; a quick update of prices and stock.
To change this skill read `references/maintenance.md` and check the result against `references/regression-cases.md`: the source of truth is https://github.com/MainMask/iherb-best-supplements, not the installed copy.
