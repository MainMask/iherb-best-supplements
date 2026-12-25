---
name: "iherb-best-supplements"
description: "Топ-10 добавок категории на iHerb по единой методике (Prop 65, чистота, цена, отзывы) с заметкой для Notion; также проверка, сравнение с прошлой заметкой и обновление готового топа или шорт-листа. Используй, когда просят выбрать лучшую добавку на iHerb, составить или обновить шорт-лист, сравнить бренды. Ranks the best supplements of an iHerb category (purity tests, Prop 65, brand checks, price per dose, reviews); use when asked to pick, compare or update a shortlist of iHerb supplements."
---

# Top-10 supplements of an iHerb category

**Language.** These instructions are in English to save context. Everything the user sees — chat replies, the document, the Notion note, product pros and cons, exclusion reasons — is written in the user's language. Text in «guillemets» and the Notion template below give the exact wording in Russian (the author's language): use it as is for a Russian-speaking user, otherwise translate it and keep the structure. Notion property names of the brand database (Бренд, Проверено, Провал теста…) must match the database exactly; the defaults are Russian and are mapped in `BRAND_FIELDS` in `scripts/notion_brands.py`.

Reference files (read each when you reach its stage):
- `references/iherb-access.md` — how to open the catalog, product pages, reviews and brand sites; which price to take.
- `references/brand-checks.md` — brand checks field by field; the brand database in Notion.
- `scripts/score.py` — all scoring; input format is in the script header. `scripts/test_score.py`, `scripts/test_browser.js` and `references/regression-cases.md` — how to check the skill after any edit to it (automated tests and cases from past runs).
- `scripts/browser/*.js` — ready-made browser JavaScript: `catalog.js` (category catalog), `products.js` (product pages), `reviews.js` (1–3★ reviews), `registries.js` (California AG Prop 65 notices, FDA warning letters, NSF and IFOS registries). Pass the file text to `javascript_tool` as is; usage is in each file header. Don't rewrite these parsers: they already handle false matches, timeouts and hidden output.
- `scripts/notion_brands.py` — brand database rows from Notion → the `brands` section of `data.json`.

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
| Weights | Verified quality 40 / Brand 15 / Composition 15 / Price 15 / Reviews 15 |
| Prop 65 | at the end of the top: after all products without Prop 65, flagged (rule 1) |
| iHerb region | US. If the user names another country or gives regional links (am.iherb.com), use that region: its prices, currency and stock |
| Prices | the region's version of iHerb and its currency, with the date; US — USD. All prices of one top come from one region and aren't converted |
| Notion page | find the user's note for this category (e.g. a supplements database or page) if Notion is connected |
| Brand database | the «Supplement Brands» database in Notion, if the user has one (`references/brand-checks.md`) |
| Output | document (Docs) + Notion note; for a «проверочный прогон» / «тест навыка» (test run) — chat only |

Presets:

| Category | Form | Format | Price per | Reference | Normal properties (not penalized in reviews) | Category specifics |
| --- | --- | --- | --- | --- | --- | --- |
| Creatine | monohydrate | powder | 5 g monohydrate | Creapure® / Creavitalis® (AlzChem) | taste, poor solubility, clumping, bloating, water retention, "felt no effect" | — |
| Caffeine | anhydrous | capsules / tablets | 100 mg caffeine | PurCaf® | bitter tablet, jitters, insomnia, fast heart rate, anxiety, "works weakly" | — |
| L-theanine | L-form (DL- is a different form) | capsules, including softgels | 200 mg L-theanine | Suntheanine® (Taiyo) | drowsiness, "felt no effect", mild headache, capsule size | — |
| Omega-3 (fish oil) | fish oil concentrate with both EPA and DHA (TG, rTG or ethyl esters), EPA + DHA at least 50 % of the oil | capsules (softgels) | 1 g EPA+DHA (`by_amount`) | none | fishy burps, mild fish smell, reflux, capsule size, "felt no effect" | flavor is normal (lemon); normal excipients: tocopherols, rosemary extract, flavor oil, enteric coating; certificate: IFOS; also look for oxidation tests (peroxide, anisidine, TOTOX). Other forms: krill, algae, cod liver, 3-6-9, EPA-only, DHA-only |

For a new category build the same row yourself before Stage 1 and state it in the methodology. Never borrow another category's row. Columns:
- **Price per** — a dose of the active substance: name what counts as active before collecting data (rule 4).
- **Normal properties** — from the substance's label and safety reviews: what buyers say about the substance itself, not about the quality of a particular bottle.
- **Category specifics** — whether flavor is normal; excipients that do a job in this category (they don't break `clean_excipients`); the category's own certification program and tests, if any; which look-alike forms are other forms. Nothing special — «—».

## Default rules
These are the defaults the skill was built with; the user can override any of them in the request (e.g. «Prop 65 не учитывать», «я прохожу допинг-контроль»).
1. Prop 65 is checked for the specific product in two places: the iHerb product page and the page of the same product on the brand's official site (how to search — `references/iherb-access.md`). A warning in at least one place — the product may enter the top, but only at the end: below every product without Prop 65, whatever its score (among themselves such products go by score). If 10 products without Prop 65 exist, products with Prop 65 go to «Прошли фильтр, но не вошли». The row of such a product carries the flag «⚠ Prop 65: {вещество}, {где: iHerb / сайт бренда}», and it never appears in «Лучшее качество», «Лучшая экономичность», «Лучшая альтернатива» or «Мой выбор». A warning only on a flavored variant (the top uses the unflavored one), on other products of the brand, or a general site-wide notice does not demote the product — it goes into cons / the Prop 65 line. No product page on the brand site — the product is not demoted: «на сайте бренда не проверено: страницы товара нет», add to manual review. A warning on only one package size (e.g. 1 kg has it, 300 g doesn't) — use the size without the warning in the top and mention it in cons; price by that size even if it costs more per dose.
2. The user is assumed not to be drug-tested: independent tests for purity, content and heavy metals matter more than anti-doping certificates. Informed Choice / Informed Sport test for banned substances, not purity. If the user says they are tested in sport, keep the scoring but name anti-doping certificates first in pros and recommend only products that have one.
3. Only a pure single-ingredient unflavored product (flavored is fine where the preset says flavor is normal). Flavored versions = the same product. Excluded: blends (including products "pure" by name whose Supplement Facts list a second active ingredient: inositol, glycine, a vitamin, tea extract), gummies and alternative forms. An alternative form is a different compound (HCl instead of monohydrate, another salt, DL- instead of L-) or modified release/delivery (sustained / XR / SR, microencapsulated, liposomal, "enhanced absorption" via a delivery technology). Format is not form: capsule, veggie capsule and a softgel with a plain fill (substance in vegetable oil) are one format, "capsules"; softgel oil and gelatin count only as excipients. Tablets, powder, chewables and liquids are other formats. Micronized (finer milling) is the same form but a separate brand version: certificates and tests do not carry over between regular and Micronized. Stick packs and sachets of the same powder are a package size, not a format: the same listing, used for price only if cheaper than the tub. The same substance from another source (natural caffeine from coffee beans or tea, synthetic or fermented) is the same form; the source counts only via reference raw material and in pros/cons.
4. **Everything is counted by the active substance** from Supplement Facts — price, dose and units per dose — never by the weight of the capsule, salt, oil or extract. Magnesium: elemental magnesium, not magnesium glycinate; fish oil: EPA+DHA, not oil; an extract: its standardized active, not the extract. Two products cost the same and one has 40 % less active substance — the other is the better value. The label doesn't state the amount of the active (only a blend, a salt without the elemental amount, an unstandardized extract) — exclude the product: «amount of the active substance not stated». Low concentration gets no penalty of its own: it already costs points in price and units per dose.

## Stage 1. Catalog
- Collect every listing in the category: brand, name, form, size, price, rating, labeled review count, link. Pages 2+ in the browser (method — `references/iherb-access.md`), iHerb search as a supplement. State how many of N listings were reviewed and how; if not all, say so.
- The work is long and the browser may disconnect mid-run. After each stage save what you collected to the working folder (catalog, product data, `data.json`) so you can resume where it broke instead of starting over.
- Unreviewed listings may be left unloaded if they certainly won't reach the top 10: e.g. all are level D with no certificates and no reference raw material, and a script run shows even the cheapest of them below 10th place. Say so in the output with that justification.
- **One product — one row, no duplicates.** Package size, gelatin type (bovine / fish), coating and flavor don't make a new product: same brand, same substance, same amount per unit = the same product. Take the largest package in stock on the region's iHerb, even if a smaller one is cheaper per dose (then say so in pros/cons); exception — rule 1: a package without a Prop 65 warning beats a larger one with it. Give such listings the same `product` value in `data.json`: the script keeps one and prints the rest.
- A category page can miss products that iHerb sells. After the catalog run `ihCatalog.search` with the substance and with names from independent rankings and registries (Labdoor, the category's certification program, NSF), and add what's missing.
- Different strengths or raw materials of one brand (100 and 200 mg; regular and reference raw material) are different brand versions: each gets its own score, the best one sets the brand's place.

## Stage 2. Filter
Exclude other forms and formats, blends (check the Supplement Facts of every candidate, not just the name — rule 3), gummies, brands from "Do not consider", discontinued products and products out of stock on the region's iHerb. Each exclusion gets a one-line reason; "out of stock" is a separate group, since it may be temporary. Products with Prop 65 are not excluded: they pass with `prop65: true` and go to the end of the top (rule 1).
Rating floor: a product rated below 4.0 with 100+ reviews is excluded — on iHerb the typical rating is 4.6–4.8, so hundreds of buyers giving less is mass dissatisfaction, not noise. Below 100 reviews there's no floor: a few ratings are too random (the Bayesian rating handles them). `score.py` applies the floor itself and prints who it excluded; list them in exclusions with the rating and review count.

## Stage 3. Data
- **Product (iHerb):** exact name, size, price and regular price during a sale (which to take — `references/iherb-access.md`), unit count, amount per unit, rating, review count, Supplement Facts, other ingredients, raw material, testing claims, Prop 65. Don't compute price per dose or dose fit yourself — pass `price`, `units`, `unit_amount`, `dose`, `form` to the script.
- **Review count** — only a labeled one: "Based on N ratings", "N ratings" or "N Reviews" next to the rating (including the `title` of `.rating-count` in the catalog). Never "N sold in 30 days" or bare numbers. Try to take all products from one source on one date; if impossible (some pages are cached copies), give the date range.
- **Date first listed on iHerb** — "First available" on the product page, in `first_available` (YYYY-MM). The script flags products with fewer than 50 reviews or listed under a year, and fewer than 50 reviews also lower the score a little; still, a certificate can lift such a product to the top before buyers have had time to find problems.
- **Negative reviews** — finalists only (places 1–12 after the first full scoring): read at least the 20 latest 1–3★ reviews with `reviews.js` (how to open — `references/iherb-access.md`). The goal is a pragmatic picture of what goes wrong with this particular product, not a second rating. Pass to the script:
  - `low_reviews_total` — how many 1–3★ reviews exist ("Customer reviews (N)" on the filtered page; `reviews.js` prints it as "low total"), and `low_reviews_read` — how many you read. The script shows the 1–3★ share against the category median and flags an unusually high share; it's not scored (the rating already counts), but a flagged share goes into the output and cons.
  - `complaint_themes` — themes CONFIRMED by reading, with the number of reviews. Keywords produce false matches ("weigh" in "weight training", "reduces palpitations" under side effects), so count only reviews that really say it. Serious themes: `fake` (counterfeit, different packaging), `foreign` (particles, insects, hair), `spoiled` (expired, mould, bad smell), `seal` (broken or missing seal, leaking), `underfill` (less than stated, weighed). Minor: `side` (side effects beyond those normal for the substance), `taste`, `noeffect`, `other`. Leave out the substance's normal properties (table in Parameters) — they're not product defects; list them in the methodology.
  - The script turns themes into a penalty on the Reviews score: a theme counts from 3 reviews; serious themes weigh much more than minor ones (details in the script header). A serious theme with 5+ reviews is flagged MANUAL REVIEW: don't decide alone — show the user the examples and ask whether to keep the product in the top.
  - A single serious complaint (e.g. a weighed underfill at the leader) isn't penalized but goes into the output and cons.
  - Couldn't open the reviews — no themes, and the flag «отзывы не просмотрены». Products outside the top 12 aren't read and get no flag.
- **Brand site:** Prop 65 (rule 1), testing and manufacturing claims.
- **Independent sources:** ConsumerLab (free news pages list the tested and approved products), Labdoor, Consumer Reports, SuppCo, Clean Label Project, NOW Foods tests, Informed Sport / NSF / USP registries, plus the program and tests from the preset's «Category specifics». Search both ways: "{brand} {substance} test" and "{substance} test failed". A failure reported only second-hand (forum, blog, retelling) isn't scored: name it in the output with its source.
- **Brand:** first `python3 scripts/score.py data.json --shortlist 15`, then a full check of the 15 finalists per `references/brand-checks.md`. First pull records from the Notion brand database (`scripts/notion_brands.py rows.json --merge data.json`) and check only brands missing there or whose record is older than 180 days. Check the penalty fields (FDA, failed test, brand Prop 65) before reading reviews: they usually shift more places, and reviews are read only for the final finalists.
- **Evidence levels per product:**
  - A — an independent lab with published numbers for this product (including a Labdoor page with measured content and heavy metals);
  - A also covers a category certification program that publishes numbers per lot (IFOS for fish oil): the registry lists this exact product and at least one lot that hasn't expired, with a report. The date in the registry is the lot's expiry, not the test date — don't put it in `test_year`. A certificate of the raw material or its supplier only (KD-Pür®, vivoMega®, Golden Omega®) isn't a test of the product: at most C, and say so. The program's logo without a registry entry is a bare badge — D;
  - B — a current independent certificate that verifies content and contaminants (NSF Certified for Sport, NSF Contents Certified, USP Verified);
  - C — verifiable data without independent numbers for the product: a published COA of this product or batch (including iTested, CheckMySupps — the report itself, not an "iTested" or "Coming Soon" badge); a public "pass" / "Approved" verdict from ConsumerLab or Labdoor for this product (numbers paywalled; give the test year and the exact name of the tested version); a group independent test with a public "all passed" result without per-product breakdown (e.g. SuppCo) — flagged «групповые цифры»; a named third-party lab or program without results; only an anti-doping certificate (Informed Choice / Informed Sport);
  - D — nothing, or only bare badges and phrases without a named lab or documents ("Lab Tested", "Third Party Tested", "Tested for Purity & Potency", "GMP", "cGMP Facility").
  A badge on the page doesn't raise the level; a document does. Inclusion in a review with an unknown result (the product is on ConsumerLab's tested list but the verdict is paywalled) gives no level — it's only a mention in pros. If a review reports a failure without naming the product, every brand in that review keeps `failed_independent_test` null with the reason «итог платный». Reference raw material doesn't raise the level: it counts in Composition. For a one-off test (ConsumerLab, Labdoor, SuppCo, batch COA) set `test_year`: older than 3 years — flag «устарел»; older than 5 years — the script drops it to D itself. For current NSF / USP certificates give no year, but check in the registry that the certificate exists now and covers the same package size sold on iHerb (one brand can have separate records for 450 g and 500 g).
- **Reference raw material** (`reference_raw`) = true only if the label or Supplement Facts name the raw material so it unambiguously maps to the reference manufacturer: Suntheanine® / Taiyo; Creapure® or Creavitalis® / AlzChem (both brands come from one AlzChem plant in Germany); PurCaf®. Similar names ("Sun Theanine®", "L-Theanine from green tea", "German creatine") without such a statement — false, and add to manual review.
- **Excipients** (`clean_excipients` = true): only the capsule shell and at most two simple fillers / anti-caking agents (rice flour, tapioca powder, MCC, silicon dioxide, cellulose). Excipients that the preset names as normal for the category don't count either. Otherwise magnesium stearate, stearic acid, "vegetable stearate", disintegrants (croscarmellose, sodium starch glycolate), phosphates and calcium carbonate as filler, coating, colors, added amino acids and salts (leucine, calcium laurate) — false. Softgel oil counts as one filler. Powder with no additives — true.
- **Dose fit** (the script computes it from `units`, `unit_amount`, `dose`, `form`): exact — dose = one or two whole units (2 × 100 mg for a 200 mg dose), or powder; few — three units; many — four or more; split — a tablet can be split and is a multiple of the dose; over — the dose can't be made from whole units (150 mg at a 200 mg dose: price of two capsules, 300 mg). With `form: "by_amount"` nothing is rounded: up to 2 units per comparison amount is exact, up to 3 few, more — many. In the note, for over-products say how many units the price covers («$0.49 за 2 капс.»).
- **Honesty:** don't carry certificates and tests between versions (regular → Micronized, regular → reference raw material, 150 mg → 200 mg); don't retell paywalled numbers; call group results without breakdown what they are; a high rating with < 100 reviews is not a strength; prices from a regional version get «≈»; every fact has a link.

## Stage 4. Scoring (script `scripts/score.py`)
Put the data of products that passed the filter into JSON per the script header and run `python3 scripts/score.py data.json` (first pass with `--shortlist 15`). Don't recompute scores by hand or write your own scoring code; the rules below are for understanding and for the Методика section.
Scheme: hard filters (stage 2), then a weighted sum of five non-overlapping criteria, each on a 0–100 scale. Each fact counts in only one criterion: checks of the product itself go to Quality, checks and history of the brand as a whole go to Brand.
- Verified quality: A 90, B 65, C 35, D 15; +5 for each additional independent confirmation (max 100); a test older than 5 years — D.
- Brand: age ≥ 10 years +20, 5–9 years +10, under 5 or unknown 0; line certificates and tests nsf_usp +30, lab_pass +15, informed +15; GMP in a registry +15; manufacturer disclosed +10; public COAs +25. Penalties: serious_fda recent −40, old −20; failed independent test −30; Prop 65 within 5 years −15; null (Notion «не проверено») — no penalty, with a warning for top-12 brands. Total 0–100. The script flags young (< 5 years or age unknown) and unverifiable brands; if such a brand leads, say so in the output. There's no hard ban on first place.
- Composition: reference raw material +40; clean excipients +30; dose fit: exact +30, few or split +10, over or many 0.
- Price: 100 × Pmin / p, where p is the price per dose and Pmin the lowest among products that passed the filter.
- Reviews: Bayesian rating R* = (v × R + m × C) / (v + m), where v is the review count, R the product rating, C the mean rating of brands that passed the filter, m the median review count among them (one version per brand — the one with most reviews). Score = (R* − 4.0) × 100, minus the complaint penalty, minus 30 × (1 − v / 50) for a product with fewer than 50 reviews (at most 4.5 points of the total: little data is a minus, not a neutral rating), clamped to 0–100. Complaint penalty: serious themes 10 + 5 per review over 3 (together ≤ 30), minor themes 2 + 1 per review over 3 (together ≤ 5); a theme with fewer than 3 reviews isn't penalized. So three counterfeit or spoilage reports cost about as much as a step down in evidence level, while taste complaints barely matter.
- If no product without Prop 65 has level A: weights quality 25 / brand 20 / composition 20 / price 20 / reviews 15; say so in the output. Products with Prop 65 don't affect this: they sit at the end and must not change the weights for the others.
- Prop 65 on the product itself: scored as usual, but placed after all products without Prop 65. Price and review baselines are computed over products without Prop 65 only. Within a brand, the version without Prop 65 sets the brand's place before the version with it.
- Total is the weighted sum; ties go to higher quality. No manual adjustments: category specifics go to pros and cons.
- One brand — one place in the top; the best version sets the place, the others share its row with their own scores.

What the script reports and what to say in the output:
- **Robustness** (quality weight ±10 and brand weight ±10, taken from price): if the leader or the top-3 changes — say so.
- **Near tie** (< 0.5 points at the 1/2, 3/4, 10/11 boundaries) — name both, don't present one as clearly better.
- **Sales:** if a product is in the top only thanks to a discount, or the leader at regular prices differs — say so.
- **Test age:** name outdated tests in the product's pros with the year.
- **Unchecked penalties and stale brand checks** among the top 12 — check and rescore before the output.
- **New products** (fewer than 50 reviews or on iHerb under a year): if in the top 3 — say so plainly and name the nearest alternative with a long review history.
- **Complaints** (top 12): 1–3★ share and whether it's HIGH, confirmed themes, penalty, MANUAL REVIEW flags, and whose reviews weren't read yet. HIGH share or a MANUAL REVIEW flag — say so in the output; MANUAL REVIEW — ask the user before finalizing the top.
- **Quality distinguishability:** level D for 60 % of brands or more — say plainly that verified product data is nearly absent and the order is driven by brand and price, and name who has better data.
- `--compare "A" "B"` breaks down the difference between two brands by criterion — use it to explain the order and to compare with a past note.

## Stage 5. Output
1. A document (Docs) titled «Топ-10 {категория} на iHerb ({месяц год})» — except in a test run: short conclusion; top-10 table with scores; a comment on each; brand table (age, line certificates, GMP in registry, manufacturer, COA, FDA, Prop 65 — each with a link, score, flags, check date); passed the filter but didn't make it; excluded with reasons; full list of what was reviewed; methodology and sources; what remains unchecked. All in Russian.
2. A Notion note in a markdown code block, in the user's table format (keep this template verbatim, in Russian):

```markdown
## {Категория}: шорт-лист лучших добавок (iHerb)

| # | Добавка | Сырьё | Цена | $ / {доза} | Плюсы | Минусы |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | [**Бренд, продукт, дозировка × макс. фасовка**](https://www.iherb.com/pr/...)<br>[Вторая версия](https://www.iherb.com/pr/...) | ... | $X<br>$X2 | $Y<br>$Y2 | ... | ... |

**Лучшее качество:** ... (только без Prop 65)
**Лучшая экономичность:** ... (только без Prop 65)
**Лучшая альтернатива:** ... (только без Prop 65)
**Независимые тесты:** ... (с годом)
**Prop 65:** ... (проверено на iHerb и сайтах брендов)
**Не вошли:** ... (с причинами; почти ничьи на 10-м месте — здесь)
**Мой выбор:** ... (только без Prop 65) — причина в одно предложение.
**Цены на:** {дата}, американская версия iHerb{; акции: …}.
```

Products with Prop 65 are the last table rows, with «⚠ Prop 65: …» as the first item in «Минусы». For finalists whose reviews were read, end «Минусы» with a complaints line: «Жалобы: {тема} ({N}), …; доля 1–3★ {X} %» — only themes confirmed by reading (serious ones first), the share only if flagged HIGH, plus a single serious complaint if there was one (e.g. «Жалобы: комки (4); одиночная — недовес 366 г из 450»). Nothing confirmed — no line. Normal properties of the substance don't go into this line. Mark a sale price «(−N %)». In the «Цены на» line name the region the prices come from; for a region other than US use its currency in the price columns too. Links stay www.iherb.com. Links only https://www.iherb.com/pr/..., opened or found in iHerb results; the largest size; versions of one brand in one row separated by <br>, the best-scoring first and bold. If the Notion page found uses a different table format, keep its columns instead of this template.
3. If there's a Notion page: offer to replace its shortlist section, update the brand database (`references/brand-checks.md`) and attach this run's `data.json` as `data-YYYY-MM-DD.json` at the end of the shortlist section. The saved `data.json` is what makes a quick price update possible without a full run. Don't touch other sections; write nothing without the user's consent.
4. If your pick isn't the product in first place, add the reason to its line and say so plainly wherever you recommend it (chat, document, note): what the score counts in favor of the leader (`--compare`) and what it doesn't count that made you choose another. The table and the advice must never disagree silently.
5. In chat: the leader, the best value, the main caveats (robustness, near ties, sales, quality distinguishability), the manual-review list with links.

## Stage 6 (on request). Usage note
Check each claim against professional society positions (e.g. ISSN) and systematic reviews: confirmed / disputed / not supported, with a source. If the PubMed connector is connected, find these there (`search_articles` with a few key terms, e.g. "creatine position stand", "L-theanine systematic review"; prefer position stands, systematic reviews and meta-analyses, newest first) and cite each by PMID with a link; otherwise use web search. Propose corrected text in the same structure; give the upper safe daily dose and main contraindications if the sources have them.

## Stage 7. Self-check
Verify the script input against sources: Supplement Facts (no second active ingredient); price without promo codes or in-cart discounts, regular price during a sale, one region and currency for all; unit count and the active substance per unit (not the weight of the salt, oil or extract); evidence level (no C for a bare badge; test year); excipients; review count (labeled); complaint themes counted only from reviews read and confirmed, without the substance's normal properties; every brand field from a primary source, no null in penalty fields for the top 12; no product certificate counted in both Quality and Brand. Confirm Prop 65 for every top product in both places; check nothing was carried between versions; no two rows are the same product in another package, gelatin, coating or flavor; your pick is explained if it isn't first; check the links. If fewer than 10 passed the filter, say so — don't pad with weak listings.

## Short scenarios
- **Reviewing an existing top:** same methodology, but take the dose, columns and exclusions from the top itself; fix facts, change the order only with an explanation.
- **Comparing a new run with a past note:** first open every link in the note and check availability (discontinued, out of stock, size changed) — this often explains discrepancies faster than scores. Then a «совпали / появились / пропали» table with a one-line reason (filter, score, availability); for each place shift — `--compare` and the contribution of each criterion in points; separately — where the note is wrong (stale prices, another region's prices, unsourced facts) and where the skill may be wrong. Write nothing to Notion unless asked.
- **Prop 65 across several tops:** table «Продукт | iHerb | Сайт бренда».
- **Top of the user's own list or of one brand** ("rank these links", "a top of NOW Foods only"): the same data, checks and scoring, but only the given products or the brand's products; add nothing else.
  - A product the full top would exclude stays, with the reason in cons (e.g. "not a concentrate: 27 % EPA+DHA"). A Prop 65 warning still sends it to the end; an unknown amount of the active — to the end without a price score, outside the table.
  - Own list: products of one brand share a row, the best first and bold, and say which one is preferable and when to take the other. One brand: each product is its own row (set `brand` to the product name and copy the brand's record), still without duplicates (Stage 1).
  - Fewer than 10 products — the top is that long; don't pad it. If no level A is left, the weights change (stage 4): say that these scores can't be compared with the full top.
  - Say how the pick would do in the full top of the category if one exists.
- **Candidate for the top:** compare with the nearest place on raw material, price per dose, size, checks, Prop 65 (`--compare`).
- **Quick update** («обнови цены», «проверь, что в топе всё в наличии», «освежи шорт-лист») — no catalog, brand checks or review reading; minutes instead of an hour:
  1. Take the past data: the `data.json` attached to the Notion page. If there isn't one, build `data.json` only for the products in the note: product pages (`products.js`; for region US — the fetcher for USD), evidence levels from the note's pros with links checked, brands from the brand database.
  2. For each link in the note update the price (same region and currency as in the note, no promo codes), regular price during a sale, availability, discontinuation, rating and review count, Prop 65 on iHerb.
  3. Run `score.py`; change places only by score. If the top's brands have no records in the brand database and no `data.json` with a `brands` section exists, don't change places: without the Brand criterion everyone has 0 points, so a fifth of the weight is missing and the order rests on an incomplete score; a move found that way may reverse once brands are checked. In that case update only the facts and offer to check the brands. With brand data in place, places follow the score even when the result differs from the old note — then explain the move with `--compare` (e.g. on L-theanine a much cheaper product can rise on price alone) and let the user decide whether the note should change.
  4. Give a short summary: what got pricier or cheaper, what ran out or was discontinued, whether places changed and why (`--compare`).
  5. Mark what wasn't updated (brands, reviews, new products in the category) and offer a full run if the past one is older than 6 months or more than two listings were discontinued.
  A quick update doesn't find new products in the category — say so in the output.

## Maintaining this skill
The source of truth is the repository https://github.com/MainMask/iherb-best-supplements (the skill lives in `skills/iherb-best-supplements/`; in a fork, use your fork's URL). When the user asks to change or improve this skill:
1. Attach and clone the repository and edit the files there, not a copy of the installed skill — the installed copy may be older than the repository.
2. Run `python3 skills/iherb-best-supplements/scripts/test_score.py` and `node skills/iherb-best-supplements/scripts/test_browser.js`, and walk through `references/regression-cases.md`; add a regression case for any behavior you change, and a line to `CHANGELOG.md`.
3. Commit and push to `main`. For a new version, put a `## X.Y.Z — date` section at the top of `CHANGELOG.md` in the same push: GitHub Actions then runs the tests, creates tag and release `vX.Y.Z`, packs the skill and attaches `iherb-best-supplements.skill`. No tag push is needed. Afterwards check that the tag exists (`git ls-remote --tags origin`).
4. Send the user the packaged skill to save in Claude — saving is the user's step; say so.
If the repository can't be reached (no GitHub access in this session), still make the change and deliver the package, and tell the user which files changed so they can commit them.
