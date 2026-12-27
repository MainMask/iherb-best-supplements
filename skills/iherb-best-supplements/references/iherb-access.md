# Accessing iHerb pages and brand sites

## General rules
- If an iHerb or brand page didn't open on the second attempt, open it in a browser (Claude in Chrome or the built-in one) if available. If that fails too — add it to manual review with the link. Never fill in unavailable data from memory.
- The page fetcher sometimes returns a cached copy (the response shows the copy date). Composition, Supplement Facts and Prop 65 from a copy are fine; state the copy date. Take prices per the rules below.

## Working in the browser without losing data
Ready-made scripts for every step below are in `scripts/browser/` (catalog.js, products.js, reviews.js, registries.js); the rules of this section are already built in. Write your own code only if a script broke because the site changed — and then fix the script rather than work around it.

A run takes long and the browser extension may stop responding (computer asleep, tab frozen). So:
- Run long `fetch` loops (catalog, dozens of product pages) in the background and don't wait for them in one call: a call that waits for the whole loop times out after about 45 s, although the loop keeps running. Pattern: start `(async () => { … })()`, immediately return `'started'`, then poll a progress counter.
- Put a timeout on every request (`AbortController`, 20 s) and keep at most 3–4 requests in parallel: otherwise one hung request stalls the whole loop.
- Store results in `window` (lives until you leave the page) or `sessionStorage` (survives navigation within the site). After each stage also save a digest to the working folder so you can resume after a disconnect.
- One string in the tool output is cut at 1,000 characters (return an array of shorter strings instead), and lines that look like cookies or query strings may be hidden entirely. Print short lines in parts, and keep only letters, digits and simple punctuation in the output.
- In `browser_batch`, actions after navigating to another site don't run: one batch per site.

## Embedded page data (checked 2026-12-13)
Useful when a script breaks and you need another source:
- Catalog pages contain no product data in JSON (only BreadcrumbList and FAQPage JSON-LD), and there is no `__NEXT_DATA__` anywhere on iHerb now. The catalog must be parsed from HTML (`catalog.js`).
- Product pages carry a JSON-LD `Product` block: name, brand, `offers.price` and `priceCurrency` (local currency on a regional site), `offers.availability`, `aggregateRating.ratingValue` and `reviewCount` (= "Based on N ratings"), `gtin12`, size. Supplement Facts, Prop 65, "First available" and certifications are not in it — they come from the page itself (`products.js`). `window.PRODUCT_DETAILS` holds only IDs and a purchasable flag.
- The star distribution (5★…1★ counts) is drawn by the reviews widget after the page loads in a browser; it isn't in the HTML that `fetch` returns. It's not needed: "Customer reviews (N)" on the reviews page filtered to 1–3★ equals the sum of the 3★, 2★ and 1★ counts (Thorne creatine: 215 + 37 + 43 = 295 of 6,987 ratings), so `low_reviews_total` / `reviews` is already the exact 1–3★ share.

## Category catalog
- Page 1 (`www.iherb.com/c/{category}`) usually loads without a browser and gives USD prices and an "N results" count. Check whether it's a cached copy.
- Pages 2+ (`?p=2` …) are closed without a browser. In the browser open the category page (the browser may redirect to a regional site, e.g. am.iherb.com), load `/c/{category}?p=1…N` via `fetch` from the same site, parse the responses with `DOMParser` and collect from each `.product-cell-container`:
  - `a.absolute-link` or `a.product-link`: `title` attribute — name, `href` — path `/pr/...` (convert the link to www.iherb.com);
  - `.rating-count`: `title` attribute like "4.7/5 - 1,234 Reviews" — rating and labeled review count;
  - "Notify me" / "Out of stock" in the card text — out of stock.
- `catalog.js` takes the category's options: `format`, `flavored`, `keep`, `exclude`. Set them from the preset; without `format` nothing is dropped by format.
- The category can miss products that iHerb sells (Legion Triton fish oil, December 2026): run `ihCatalog.search([...])` and look through `list(0, 40, 'extra')`.
- Screen out blends by keywords (with, &, +, plus, GABA, magnesium, caffeine, melatonin, gummies, chewable, drops, liquid, powder, lozenge…), and look through the screened-out ones by eye. Keywords give false matches: "hydration" catches "monohydrate", "with" catches "Made with Creapure®". Match on word boundaries (`\bhydration`) and check excluded listings with reference raw material separately.
- Check candidates' Supplement Facts by loading product pages in the same background loop. The words "NSF", "ISO", "GMP", "iTested", "Informed" appear in the header and footer of every iHerb page — search for them only inside product blocks (Overview, Supplement Facts, Certifications), otherwise every product "has" them.

## Prices of another region
If the region isn't US, open the products on its site in the browser (am.iherb.com and so on): `products.js` returns `price`, `currency` and `availability` from the page. Put the currency in `data.json` (`currency`). Prices of regions differ by more than the exchange rate, so they can change the order: in December 2026 Viva Naturals fish oil was 32 % cheaper per gram than Sports Research in the US and only 8 % cheaper on am.iherb.com. Never convert or mix them. A site can show a currency chosen by the user (rubles on am.iherb.com) — take it as is.

## USD prices (region US)
A regional site hides products sold only in the US (December 2026: Mason and Nature Made D3 1000 IU × 300 were missing on am.iherb.com; a direct link there answers HTTP 451). For a US top, after the regional catalog search www.iherb.com too: the fetcher, or a browser that opens the US version, for the substance and for the brands found in the registries. If the US version can't be opened, say that US-only products may be missing.

If the browser opens a regional version (prices in rubles, drams, etc.), the browser catalog is good only for picking candidates and choosing the size. Get USD for finalists like this:
1. Category page 1 on www.iherb.com via the fetcher.
2. The product page on www.iherb.com via the fetcher. The response may be a cached copy — put its date next to the price. If copies have different dates, give the range in "Prices as of". Put the date into `price_date` (a live page — today).
   A copy older than 14 days isn't enough for a finalist: open the page of another package size of the same product — it lists the prices of all sizes and may be live (no copy date in the response). In December 2026 the October copy of Sports Research fish oil ×180 showed $56.62 while the live ×60 and ×120 pages showed $78.97 for it; the old price would have made it the leader. Take the price from the newest page; no newer one — keep the old price with its date and name it in the output.
3. Search results with a price on www.iherb.com.
Don't guess the product page address: find it in search results. If results show only a regional iHerb page (ca., uk., etc.) or a mirror with the same ID (vitacost.com/products/…-{ID}), take the `/pr/{slug}/{ID}` path from it and open it on www.iherb.com.
If USD can't be obtained, don't convert the regional price; mark it "≈" with the source and add it to manual review. Don't change the currency in site settings without the user's consent: they are the user's settings.

Which price to take:
- `price` — the current page price without promo codes ("code …") and without in-cart-only discounts ("Save 25% in cart"): not everyone sees them, and not always.
- `regular_price` — the regular price if the page shows a sale ("48% off $24.40"). The script checks itself whether the product stays in the top without the sale.
- For price, the largest package in stock (SKILL.md, Stage 1).

## iHerb product page
Needed: exact name, size, availability (In stock / Out of stock / Discontinued; HTTP 410 — discontinued), rating and labeled review count, full Supplement Facts (a second active ingredient = blend), other ingredients, raw material, testing claims, Prop 65, "First available". The fetcher usually doesn't expand the collapsible "Certifications" and "Quality standards & manufacturing" sections — if the evidence level depends on them, open the page in the browser.

iTested reports: `products.js` returns their links in `itested` (images or PDFs, one per lot) and `list()` marks them `iT`. Open each and read the lab, lot, date, content and heavy metals; take the newest. An empty list means no report, whatever badge the page shows.

## Reviews
iHerb reviews load via script: `fetch` of the reviews page doesn't return them, and `ugc/api` answers 404. So open the page in the browser and read the text after it loads.
- URL with the needed filter (a regional version works too): `/r/{same path}/{ID}?sort=2&ratings=1&ratings=2&ratings=3&isshowtranslated=true&p=1`. `sort=2` — newest first; `ratings` — 1–3 stars; `isshowtranslated=true` — machine translation to English, handy for theme search; `p` — page of 10 reviews. The top of the page shows "Customer reviews (N)": how many such reviews exist in total.
- Take text from `document.body.innerText` and split by "Posted on": each chunk has a date, country, title and text. Element classes on the page change; don't rely on them.
- Accumulate results per product in `sessionStorage`: it survives the move to the next reviews page.
- Sometimes navigation opens another page (a reviewer's profile) — check `location.pathname` before parsing.
- Confirm keyword-found themes by reading the text (penalty rules are in SKILL.md, Stage 3).
Finalists only (places 1–12 after the first full scoring).

## Prop 65 wording
A mention isn't a warning: "guaranteed to be within Proposition 65 limits" (Dr. Tobias) says the opposite. `products.js` marks such pages `P65?` — read the sentence. A warning says the product "can expose you to chemicals … known to the State of California".

Short forms are warnings too: "Prop 65 - Reproductive harm", "WARNING: Cancer - www.P65Warnings.ca.gov".

## Prop 65 in other shops
Only the first 5 and the products you recommend (rule 1). The check must stay cheap:
- One web search per product: `{brand} {product} {size} Prop 65 warning lead`. In December 2026 it was enough for calcium + magnesium: the results quote the warning itself, no page has to be opened. Open a page only if the quote doesn't show which product it belongs to.
- Two independent shops found — stop, the rule applies. Nothing useful in the results — write `[]` and "no warning found in other shops". Don't repeat the search with other words and don't walk through shops one by one.
- Search doesn't work at all — leave the field out and say "other shops not checked". It never blocks the output.

What counts:
- The same product: same brand, strength and actives. Another package size counts (name it); a variant with an extra active, another form or another salt doesn't.
- The warning on the product page. A general Prop 65 page of the shop and questions from buyers don't count.
- Copies of one listing are one shop: Ubuy and similar resellers repeat Amazon.
- A shop page that says "Prop 65 Warning: No" is worth naming when shops disagree, but it isn't proof (21st Century Calcium Magnesium Zinc: "No" at Thrifty White, a warning on Amazon).
- A brand page with the warning text but no product named (21st Century, "Prop 65 Notification") is a general notice: name it, don't demote the product.
- Write down the substance if it's named.

## Brand site
- Don't guess the product page address: find it by search (WebSearch restricted to the brand domain, then the site's own search `/search?q=…`).
- Brand sites often answer the fetcher with an error — open the found address in the browser and search the page text for "Prop 65", "Proposition 65", "California", "P65", "WARNING".
- Some brands keep one page listing all their products with a Prop 65 warning (carlsonlabs.com/pages/prop-65-products). It's the best source: look for it first, in the footer or by searching the site for "Prop 65". The product isn't on the list — no warning.
- A "California Prop 65" link in the site footer and generic "read labels, warnings…" are not a product warning. Check which block the match is in.
- If the brand is an iHerb private label (California Gold Nutrition and other iHerb Brands), the brand site = iHerb; say so in the Prop 65 line.
- No product page on the site (site search and search results found nothing) — the product is not demoted: "not checked on the brand site: no product page", add to manual review with a link to the site.
- Discontinuation: look for "discontinued" and "while supplies last" on the brand's product page. iHerb may not say it: in December 2026 Vitacost D3 was being discontinued on vitacost.com and "In stock" on iHerb.
- Also look there for a "Certificate of Analysis" / "Lab results" link: a page with COAs by lot number means `public_coa` for the brand.
