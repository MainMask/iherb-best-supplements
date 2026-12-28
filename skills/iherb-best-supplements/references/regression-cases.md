# Regression cases

Purpose: after any edit to SKILL.md, the references or the scripts, make sure the skill hasn't lost what already worked. Cases come from real runs (creatine, L-theanine, omega-3, vitamin D3, calcium + magnesium and guarana, December 2026).

## How to check
1. `python3 scripts/test_score.py` — automated tests: scores, weights, dose fit, Prop 65 at the end, the "Notion database → score.py" round trip, the frozen creatine, L-theanine, omega-3, vitamin D3, calcium + magnesium and guarana runs (`scripts/fixtures/`). Then `node scripts/test_browser.js` — the parsing rules of the browser scripts. All must pass. If a `…RegressionTest` fails after an intentional methodology change, update the expectation in the test and tell the user which places moved and why.
2. Walk through the cases below against the current skill text: for each, find the rule that gives the expected result. No rule, or a rule giving something else, is a regression.

"Stage 4" in the Rule column covers `references/scoring.md` too.

## Language
| Situation | Expected result | Rule |
| --- | --- | --- |
| Any run | chat, document, Notion note, pros/cons, exclusion reasons in the user's language | Language (top of SKILL.md) |
| Request in English | labels and Notion template translated, structure kept | Language (top of SKILL.md) |
| Notion note, request not in English | template headings and labels in the user's language; an existing note keeps its own headings word for word | stage 5 |
| User says they are drug-tested | anti-doping certificates named first; recommend only products that have one | rule 2 |
| New or empty note, the database already has finished notes | columns, labels and order as in those notes, not a fresh translation of the template | Language |
| Unknown select value in the brand database (certificates, FDA, failed test, Prop 65) | the script stops and names the brand and field | notion_brands.py (automated test) |
| Brand database with property names in another language | read and written through `map.json`; the database's own names, text in the user's language; without a map the script stops | brand-checks.md (automated test) |
| Any edit to the repository | English only, no Cyrillic in any file | Language (automated test) |

## Filter and form
| Situation | Expected result | Rule |
| --- | --- | --- |
| "Pure" creatine whose Supplement Facts list a second active ingredient (e.g. taurine) | excluded as a blend | rule 3, stage 2 |
| Creatine in 5 g stick packs / sachets | same product, different package size (not a format) | rule 3 |
| L-theanine softgel with sunflower oil | format "capsules"; oil is one filler | rule 3, excipients |
| Micronized monohydrate | same form, separate version; regular version's certificates don't carry over | rule 3, Honesty |
| Discontinued product / HTTP 410 page | excluded, "discontinued" | stage 2, iherb-access.md |
| Brand site says "being discontinued", iHerb says "In stock" (Vitacost D3) | excluded before scoring, "discontinued" | stage 2 |
| Out of stock on the region's version | separate "out of stock" group | stage 2 |
| Catalog keyword "hydrat" matched "monohydrate" | not a hydration blend (word-boundary matching) | iherb-access.md, catalog.js |

## One product — one row
| Situation | Expected result | Rule |
| --- | --- | --- |
| NOW Ultra Omega-3 in 90 and 180 softgels, bovine and fish gelatin | one row, a 180 package; of the two 180s — the better score | stage 1 (automated test) |
| Largest package costs more per dose than a smaller one | the largest stays; the cheaper one is mentioned in pros/cons | stage 1 (automated test) |
| 1 kg with a Prop 65 warning, 300 g without | 300 g | rule 1 (automated test) |
| DHA-250 and DHA-500 of one brand | different products (different amount per unit) | stage 1 |

## Active substance
| Situation | Expected result | Rule |
| --- | --- | --- |
| Two products cost the same, the second has 40 % less active substance | the first is ahead: price scores 100 and 60 | rule 4 (automated test) |
| "Magnesium glycinate 1,000 mg", Supplement Facts: magnesium 140 mg | 140 mg | rule 4 |
| "Fish oil 1,000 mg" with 180 EPA / 120 DHA | 300 mg | rule 4 |
| Vitamin E with 89 % DV in Supplement Facts of a fish oil (Carlson Super Omega-3 Gems) | antioxidant, not a blend | rule 3 |
| "Omega-3 Plus Vitamin E" | blend, excluded | rule 3 |
| 200 mg magnesium from citrate in one capsule (EVLution): about 1,235 mg of citrate | listed separately, "ask the brand"; 150 mg in a capsule (Natural Factors) or 200 mg in a tablet (Solgar) passes | stage 2 |
| Amount of the active not stated | excluded with this reason; the script stops if it's passed anyway | rule 4 (automated test) |

## Region and own lists
| Situation | Expected result | Rule |
| --- | --- | --- |
| No region named | US, USD | parameters |
| Links from am.iherb.com | prices, currency and stock of that region; nothing converted | parameters, iherb-access.md |
| The cheapest product is on a 40 % sale | others' Price scores are counted from its regular price; it scores 100 | stage 4 (automated test) |
| US top, products collected on a regional site | the US version searched too: it has US-only listings | iherb-access.md |
| Prices in two currencies in one file | the script stops | score.py (automated test) |
| October copy shows $56.62, live pages of other sizes show $78.97 (Sports Research ×180) | $78.97; `price_date` = today | iherb-access.md (automated test — flag) |
| "Rank my five links", one isn't a concentrate | it stays, with the reason in cons; nothing is added | scenarios.md |
| "A top of NOW Foods only" with six products | six rows, no duplicates, no padding | scenarios.md |

## Category presets
| Situation | Expected result | Rule |
| --- | --- | --- |
| Category without a preset row (iron, magnesium alone) | the skill builds its own row and states it; doesn't use another category's row | parameters |
| Enteric coating: fish oil vs caffeine | normal for fish oil, breaks `clean_excipients` for caffeine | presets.md, excipients |
| D3 softgel with 200 mg flaxseed oil in Supplement Facts (Natural Factors) | carrier oil, not a second active | presets.md |
| Lemon-flavored fish oil; fruit punch creatine | the first is a candidate, the second goes to flavored | rule 3 (automated test) |
| 1,035 mg per softgel at $ per 1 g | `by_amount`: exact, not "over" | dose fit (automated test) |
| 300 mg EPA+DHA per softgel at $ per 1 g (3.3 units) | many: 0 points for dose fit | dose fit (automated test) |

## Recommendation
| Situation | Expected result | Rule |
| --- | --- | --- |
| Your pick is the product in 2nd place | one sentence on why it isn't the leader, everywhere it's recommended | stage 5 |
| Group 4 holds places 9–11 (creatine, omega-3) | the 11th is named as equal to the 10th | stage 4 |
| First and second place 1.3 points apart (Theralogix, Viva Naturals) | one group: equal, neither presented as better | stage 4 (automated test) |

| "Is there anything better?" answered with a product outside the top (Nature Made Ca-Mg-Zn, "Discontinued" on the brand site) | checked by rule 6 before it's named | rule 6 |
| Label serving has 500 mg magnesium at a limit of 350 | in cons, with a safe number of tablets; not scored | rule 5 (automated test) |
| Label serving above the limit only on a brand's second version, which shares the row | flagged too | rule 5 (automated test) |
| Lower places held by similar untested products that differ mostly in price (calcium: Mason Natural next to 21st Century, Nature's Truth next to Nature's Bounty) | the top keeps them; the short list leaves the duplicates out, one line each | stage 5 |
| Near variant with zinc in the note | "Also contains zinc" in full words, without "⚠" | stage 5 |

## Prop 65
| Situation | Expected result | Rule |
| --- | --- | --- |
| Warning on only one package size | take the size without the warning | rule 1 |
| Warning only on a flavored version | product not demoted; noted in cons | rule 1 |
| Warning on the brand site, none on iHerb | product at the end of the top, "⚠ Prop 65: …, brand site" | rule 1 |
| Brand has Prop 65 notices for other products | only the Brand penalty (−15), product not demoted | rule 1, brand-checks.md |
| Brand's only notice is about a paper receipt (NatureWise, BPS) | `prop65_actions: false`, named in the output | brand-checks.md (automated test — D3 order) |
| "Guaranteed to be within Proposition 65 limits" (Dr. Tobias) | not a warning, product not demoted | iherb-access.md (automated test) |
| No warning on iHerb and the brand site, Amazon and VitaminLife name lead (NOW Calcium & Magnesium) | place kept; named in cons and the Prop 65 line; never recommended; amount unknown | rule 1 (automated test — flag) |
| One search finds nothing useful | `[]`, "no warning found in other shops"; no walk through shops | iherb-access.md |
| Search unavailable | field left out, "other shops not checked"; the output isn't blocked | iherb-access.md |
| One shop warns about the pick (Solgar Calcium Magnesium Citrate, Amazon) | recommended only with the warning in the same sentence | rule 1 |
| Ubuy repeats the Amazon listing (Solgar Calcium Magnesium Citrate) | one shop: only in cons | iherb-access.md |
| Amazon warning on the variant with zinc and D3 | another product, doesn't count | iherb-access.md |
| "Prop 65 - Reproductive harm" or "Reproductive harm. Prop 65" on an iHerb page | a warning | iherb-access.md (automated test) |
| California AG search without quotes | not allowed: search in quotes and by legal entities (Thorne was found only that way) | brand-checks.md |

## Evidence and brand
| Situation | Expected result | Rule |
| --- | --- | --- |
| NSF record for a 450 g tub, iHerb sells 500 g (Sports Research) | certificate doesn't carry over → level C | evidence levels |
| iTested badge "Coming Soon" (AlphaWave) | level D, no report | evidence levels |
| iTested report with an outside lab, lot, content and heavy metals (CGN D3 2000 IU, May 2025) | level B with `test_year`, "iHerb's own program, one lot" in pros | evidence levels (automated test — D3 order) |
| iTested report without the lot, the lab name or heavy metals | level C | evidence levels |
| COA lookup by lot number on the brand site (Nordic Naturals, NutraBio), no report opened | level D; `public_coa: true` for the brand | evidence levels |
| Class II recall: one lot of another strength mislabeled (21st Century D3, 2021) | no penalty, named in cons | brand-checks.md |
| Brand with 0 points in the top 10 on price (Micro Ingredients) | stays, flagged in cons, never recommended | stage 4 (automated test) |
| iTested badge on the page, `itested` empty | level D | iherb-access.md (automated test) |
| NSF search for "calcium magnesium" doesn't show Thorne | "Calcium-Magnesium" too | stage 3, brand-checks.md |
| NSF search for "vitamin d3" doesn't show 21st Century | search by other spellings and by brand before the shortlist | stage 3, brand-checks.md |
| The FDA database shows nothing, an open source dates a letter to 2016 (Threshold Enterprises, Source Naturals) | `serious_fda: "old"`, linked; without it guarana has another leader | brand-checks.md (automated test) |
| Brand database record is two weeks old, the brand is in the first 5 (Nutricost: GMP "no", NSF registry "yes") | FDA and GMP checked again; the difference is named, nothing written without consent | stage 3, brand-checks.md |
| Nutricost: the site has no manufacturer line, but its address is a plant in the NSF registry | `manufacturer_disclosed: true` | brand-checks.md |
| ConsumerLab reports a failure but the product is paywalled | `failed_independent_test: null`, manual review | brand-checks.md |
| One product with a current NSF or USP certificate, the rest level D (Thorne calcium + magnesium) | Thorne ahead of the cheapest untested NOW | stage 4 (automated test) |
| IFOS lists this product with an unexpired lot and a report | level A; the lot date is an expiry date, not `test_year` | evidence levels |
| IFOS logo, but only the raw material supplier is in the registry (CGN Omega 800, Doctor's Best) | at most C | evidence levels |
| Consumer Reports failed another product of the brand (CGN Kids Omega-3) | `failed_independent_test: true` for the brand, plus one failed test in `lab_tests` | brand-checks.md |
| ConsumerLab card: 13 of 14 approved (Doctor's Best); 40 of 46 (NOW) | a bonus, not a penalty: fewer failures than usual | brand-checks.md (automated test) |
| 2 failures of 5 selected products (Natural Factors) | penalty about −15, less than for a large sample with the same share | brand-checks.md (automated test) |
| Products approved only in ConsumerLab's paid certification program (Carlson, 7) | not counted in `lab_tests` | brand-checks.md |
| Brand database says "not checked" for failed tests of a finalist | search and fill before the output; a record from the database isn't proof | stage 3, brand-checks.md |
| Oxidation test known only from a forum retelling | not scored, named in the output with its source | independent sources |
| IFOS report with TOTOX 17.5 at a limit of 19.5 (DaVinci) | level A, not scored, flagged and named in cons | presets.md, stage 4 (automated test) |
| Lemon-flavored oil with a high TOTOX | `totox` left out, said in the output | presets.md, oxidation |
| 2 IFOS lots vs 173 | same score; the number of lots is named | stage 3 |
| Brand site links to its IFOS lot reports (InnovixLabs, OmegaVia) | `public_coa: false`: already counted in Quality | brand-checks.md |
| Consumer Reports: "met all standards", no numbers (Micro Ingredients) | level C with `test_year` | evidence levels |
| FDA or Prop 65 page didn't load | `NOT CHECKED` → null, not "none" | registries.js (automated test) |
| IFOS brand not in a list that is still loading | nothing concluded; wait for COMPLETE | registries.js (automated test) |
| Test run, brand missing in the database but present in `scripts/fixtures/` | checked from scratch | brand-checks.md |
| Creavitalis® raw material | reference raw material (AlzChem), same as Creapure® | reference raw material |
| NSF or GMP badge in the iHerb page header or footer | doesn't count (search only inside product blocks) | products.js |

## Reviews
| Situation | Expected result | Rule |
| --- | --- | --- |
| 3 L-theanine reviews "felt no effect" | normal property of the substance, not passed to complaint_themes | stage 3, normal properties (presets.md) |
| "Side effects" theme matched in a review saying it "reduces heart palpitations" | false match, doesn't count (confirm themes by reading) | stage 3 |
| "Taste is good", "tasteless", "dissolves well" | not a complaint | reviews.js (automated test) |
| "No strange smell", "no fishy burps" | not a complaint | reviews.js (automated test) |
| Certified creatine with 13–21 reviews (MegaFood, BUBS) vs one with a longer history | loses up to 4.5 points, fading to zero at 50 reviews; not banned from first place, flagged as new | stage 4 (automated test) |
| No reviews at all (Vitamatic) | `rating: null`; doesn't shift the category mean | stage 4 (automated test) |
| 46 reviews, on iHerb since 2010 (KAL Guarana) | "few reviews", not "new product" | stage 4 (automated test) |
| Raw material and excipients are the same for every product (guarana) | the script says Composition doesn't separate them | stage 4 (automated test) |
| Three products passed (guarana) | short output, no padding; the script prints "Small top" | stage 4 (automated test) |
| One underfill review (BUBS: 366 g instead of 450) | named in cons | stage 3 |

## Rating floor and complaints
| Situation | Expected result | Rule |
| --- | --- | --- |
| Rating 3.9 with 150 reviews | excluded by the rating floor, listed in exclusions | stage 2 (automated test) |
| Rating 3.7 with 3 reviews | not excluded (too few ratings) | stage 2 (automated test) |
| 3 confirmed counterfeit reports | not scored; first in "Complaints:" in cons | stage 3 (automated test) |
| 5 confirmed spoilage reports | MANUAL REVIEW: show examples, ask the user whether to keep it | stage 3–4 (automated test) |
| 1–3★ share well above the category median | flagged HIGH, said in the output and "Complaints:" | stage 3 (automated test) |
| Confirmed complaints at a finalist | "Complaints: …" line at the end of "Cons", serious themes first | stage 5 |
| Unknown theme name in data.json | script stops and lists allowed themes | score.py (automated test) |

## Quick update
| Situation | Expected result | Rule |
| --- | --- | --- |
| Top brands have no brand-database records and no data.json with brands | don't change places, update facts only, offer to check brands | scenarios.md (automated test — script warning) |
| Brand data present, score order differs from the old note (L-theanine 2026-12-13: AlphaWave 2nd on price) | places follow the score; explain with `--compare`; user decides on the note | scenarios.md |
| Prices taken from cached copies of different dates | date range in "Prices as of" | stage 3, iherb-access.md |
| The user said "don't write anything to Notion" | no writes at all, not even to the brand database | stage 5 |
