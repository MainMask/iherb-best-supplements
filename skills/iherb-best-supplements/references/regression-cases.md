# Regression cases

Purpose: after any edit to SKILL.md, the references or the scripts, make sure the skill hasn't lost what already worked. Cases come from real runs (creatine and L-theanine, December 2026).

## How to check
1. `python3 scripts/test_score.py` — automated tests: scores, weights, dose fit, Prop 65 at the end, the "Notion database → score.py" round trip, the frozen creatine run (`scripts/fixtures/`). All must pass. If `CreatineRegressionTest` fails after an intentional methodology change, update the expectation in the test and tell the user which places moved and why.
2. Walk through the cases below against the current skill text: for each, find the rule that gives the expected result. No rule, or a rule giving something else, is a regression.

## Language
| Situation | Expected result | Rule |
| --- | --- | --- |
| Any run | chat, document, Notion note, pros/cons, exclusion reasons in the user's language (Russian for a Russian request) | Language (top of SKILL.md) |
| Request in English | labels and Notion template translated, structure kept | Language (top of SKILL.md) |
| Notion note, Russian request | template headings and labels verbatim («Лучшее качество», «Мой выбор»…) | stage 5 |
| User says they are drug-tested | anti-doping certificates named first; recommend only products that have one | rule 2 |
| Writing to the brand database | Russian property names exactly; Источники / Заметки text in Russian | brand-checks.md |

## Filter and form
| Situation | Expected result | Rule |
| --- | --- | --- |
| "Pure" creatine whose Supplement Facts list a second active ingredient (e.g. taurine) | excluded as a blend | rule 3, stage 2 |
| Creatine in 5 g stick packs / sachets | same product, different package size (not a format) | rule 3 |
| L-theanine softgel with sunflower oil | format "capsules"; oil is one filler | rule 3, excipients |
| Micronized monohydrate | same form, separate version; regular version's certificates don't carry over | rule 3, Honesty |
| Discontinued product / HTTP 410 page | excluded, «снят с продажи» | stage 2, iherb-access.md |
| Out of stock on the US version | separate «нет в наличии» group | stage 2 |
| Catalog keyword "hydrat" matched "monohydrate" | not a hydration blend (word-boundary matching) | iherb-access.md, catalog.js |

## Prop 65
| Situation | Expected result | Rule |
| --- | --- | --- |
| Warning on only one package size | take the size without the warning | rule 1 |
| Warning only on a flavored version | product not demoted; noted in cons | rule 1 |
| Warning on the brand site, none on iHerb | product at the end of the top, «⚠ Prop 65: …, сайт бренда» | rule 1 |
| Brand has Prop 65 notices for other products | only the Brand penalty (−15), product not demoted | rule 1, brand-checks.md |
| California AG search without quotes | not allowed: search in quotes and by legal entities (Thorne was found only that way) | brand-checks.md |

## Evidence and brand
| Situation | Expected result | Rule |
| --- | --- | --- |
| NSF record for a 450 g tub, iHerb sells 500 g (Sports Research) | certificate doesn't carry over → level C | evidence levels |
| iTested badge "Coming Soon" (AlphaWave) | level D, no report | evidence levels |
| ConsumerLab reports a failure but the product is paywalled | `failed_independent_test: null`, manual review | brand-checks.md |
| Level A only on a product with Prop 65 | weights as without level A (25/20/20/20/15) | stage 4 (automated test) |
| Creavitalis® raw material | reference raw material (AlzChem), same as Creapure® | reference raw material |
| NSF or GMP badge in the iHerb page header or footer | doesn't count (search only inside product blocks) | products.js |

## Reviews
| Situation | Expected result | Rule |
| --- | --- | --- |
| 3 L-theanine reviews "felt no effect" | normal property of the substance, not passed to complaint_themes, no penalty | stage 3, normal properties table |
| "Side effects" theme matched in a review saying it "reduces heart palpitations" | false match, doesn't count (confirm themes by reading) | stage 3 |
| One underfill review (BUBS: 366 g instead of 450) | no penalty, but named in the output | stage 3 |

## Rating floor and complaints
| Situation | Expected result | Rule |
| --- | --- | --- |
| Rating 3.9 with 150 reviews | excluded by the rating floor, listed in exclusions | stage 2 (automated test) |
| Rating 3.7 with 3 reviews | not excluded (too few ratings) | stage 2 (automated test) |
| 3 confirmed counterfeit reports | serious theme, penalty −10 on Reviews | stage 3–4 (automated test) |
| 5 confirmed spoilage reports | MANUAL REVIEW: show examples, ask the user whether to keep it | stage 3–4 (automated test) |
| 1–3★ share well above the category median | flagged HIGH, said in the output and «Жалобы:» | stage 3 (automated test) |
| Confirmed complaints at a finalist | «Жалобы: …» line at the end of «Минусы», serious themes first | stage 5 |
| Unknown theme name in data.json | script stops and lists allowed themes | score.py (automated test) |

## Quick update
| Situation | Expected result | Rule |
| --- | --- | --- |
| Top brands have no brand-database records and no data.json with brands | don't change places, update facts only, offer to check brands | short scenarios (automated test — script warning) |
| Brand data present, score order differs from the old note (L-theanine 2026-12-13: AlphaWave 2nd on price) | places follow the score; explain with `--compare`; user decides on the note | short scenarios |
| Prices taken from cached copies of different dates | date range in «Цены на» | stage 3, iherb-access.md |
| The user said «в Notion ничего не записывай» | no writes at all, not even to the brand database | stage 5 |
