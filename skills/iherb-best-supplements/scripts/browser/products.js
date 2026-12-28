// iHerb product pages: Supplement Facts, other ingredients, Prop 65, reference raw material, reviews, availability.
// Usage: run the file via javascript_tool on a page of the same iHerb site, then:
//   ihProducts.start(['/pr/…/71026', …], 'creapure|creavitalis')  — background; second argument — reference raw material (regex)
//   ihProducts.status()                 — how many are done
//   ihProducts.list(0, 15)              — short lines: flags | price | reviews | title | Supplement Facts remainder
//   ihProducts.get('/pr/…/71026')       — full record of one product
// itested — links to iTested reports of this product; an empty list means there is no report, only a badge.
// Flags: iT — has an iTested report: open it; REF — reference raw material in the text; P65 — a Prop 65 warning in the product text;
// P65? — Prop 65 is mentioned but not as a warning ("within Proposition 65 limits"): read p65text; 410 — discontinued.
// "NSF / ISO / GMP / iTested / Informed" appear in the header and footer of every page, so search for them only
// in product blocks (Overview, Supplement Facts, Warnings), not the whole page.
// price, currency and availability come from the page itself: on a regional site it's the local currency.
// Region US (default) — get USD with the fetcher from www.iherb.com; another region — use these prices.
(() => {
  const S = window.ihProducts = window.ihProducts || {};
  S.det = S.det || {}; S.queue = []; S.done = 0; S.total = 0;

  const fetchT = async (u, ms = 20000) => {
    const c = new AbortController(); const t = setTimeout(() => c.abort(), ms);
    try { const r = await fetch(u, { signal: c.signal }); return { status: r.status, html: await r.text() }; }
    finally { clearTimeout(t); }
  };
  const clean = (s) => (s || '').replace(/\s+/g, ' ').trim();
  const section = (t, startRe, len) => { const i = t.search(startRe); return i < 0 ? '' : t.slice(i, i + len); };

  // A warning says that the product can expose you to a listed chemical. A bare mention is not a warning:
  // Short forms count too: "Prop 65 - Reproductive harm", "Reproductive harm. Prop 65", "WARNING: Cancer - www.P65Warnings.ca.gov".
  // Dr. Tobias fish oil says "guaranteed to be within Proposition 65 limits".
  S.prop65 = (t) => {
    const warn = t.search(/known to the State of California|Prop(osition)?\.? ?65\W{1,5}(cancer|reproductive|birth defects)|(cancer|reproductive harm|birth defects)\W{1,5}((www\.)?P65Warnings|Prop(osition)?\.? ?65)|can expose you to (a )?chemicals?|warning:?[^.]{0,40}(Prop(osition)?\.? ?65|California)/i);
    const any = warn >= 0 ? warn : t.search(/Prop(osition)?\.? ?65|California residents|State of California/i);
    return { p65: warn >= 0, mention: warn < 0 && any >= 0, text: any < 0 ? '' : t.slice(Math.max(0, any - 120), any + 200) };
  };

  // iTested report links: a JSON array in a data attribute (images or PDFs, one per lot).
  S.itested = (raw) => {
    try { const a = JSON.parse(raw || '[]'); return Array.isArray(a) ? a.filter((x) => typeof x === 'string' && x) : []; }
    catch (e) { return []; }
  };

  // Price block (JSON-LD): the region's price, currency and stock.
  S.offer = (texts) => {
    for (const x of texts) {
      try {
        const j = JSON.parse(x);
        if (j['@type'] === 'Product' && j.offers) {
          return { price: +j.offers.price || null, currency: j.offers.priceCurrency || null,
            availability: (j.offers.availability || '').split('/').pop() || null };
        }
      } catch (e) { /* not JSON — skip */ }
    }
    return { price: null, currency: null, availability: null };
  };

  S.scrape = async (path, refRe) => {
    const { status, html } = await fetchT(path);
    const d = new DOMParser().parseFromString(html, 'text/html');
    const offer = S.offer([...d.querySelectorAll('script[type="application/ld+json"]')].map((s) => s.textContent));
    const itested = [...new Set([...d.querySelectorAll('[data-i-tested-certificate-urls]')]
      .flatMap((e) => S.itested(e.getAttribute('data-i-tested-certificate-urls'))))];
    d.querySelectorAll('header, footer, nav, script, style').forEach((e) => e.remove());
    const t = clean(d.body.textContent);
    const facts = section(t, /Supplement Facts/i, 900).replace(/More to consider.*/i, '');
    const other = section(t, /Other Ingredients/i, 200);
    const warnings = section(t, /Warnings/i, 600);
    const overview = section(t, /Overview|Product overview|Description/i, 900);
    const productText = [overview, facts, other, warnings].join(' ');
    const p65 = S.prop65(t);
    const rc = d.querySelector('.rating-count, a.rating-count')?.getAttribute('title') || '';
    const m = rc.match(/([\d.]+)\/5 - ([\d,]+)/);
    return {
      status, title: clean(d.querySelector('h1')?.textContent), ...offer,
      discontinued: status === 410 || /Discontinued/i.test(d.querySelector('h1')?.textContent || ''),
      rating: m ? +m[1] : null, reviews: m ? +m[2].replace(/,/g, '') : null,
      firstAvailable: (t.match(/First available:?\s*(\d{2})\/(\d{4})/i) || []).slice(1, 3).reverse().join('-') || null,
      ref: refRe ? new RegExp(refRe, 'i').test(productText) : false,
      p65: p65.p65, p65mention: p65.mention, p65text: p65.text,
      // NSF and GMP — uppercase whole words only: otherwise "nsFormulated" etc. give false matches.
      claims: [...new Set([...(productText.match(/\bNSF\b[^.;]{0,30}|\bc?GMP\b/g) || []),
        ...(productText.match(/Informed[- ](Sport|Choice)|iTested|USP Verified|Labdoor|Third[- ]Party Tested/gi) || [])])].slice(0, 6),
      itested, facts, other,
    };
  };

  S.start = (paths, refRe = '', parallel = 3) => {
    S.queue = [...paths]; S.total = paths.length; S.done = 0;
    const worker = async () => {
      while (S.queue.length) {
        const p = S.queue.shift();
        try { S.det[p] = await S.scrape(p, refRe); } catch (e) { S.det[p] = { error: String(e) }; }
        S.done++;
      }
    };
    for (let i = 0; i < parallel; i++) worker();
    return 'started';
  };

  // Supplement Facts remainder without the substance name and boilerplate: if it contains a second
  // substance, it's a blend. Set the word to remove in ihProducts.activeRe before list().
  S.activeRe = /creatine|monohydrate|creapure|creavitalis|micronized/gi;
  S.rest = (f) => clean((f || '').replace(/^.*?Container:?\s*(About|Approx\.?)?\s*[\d.,]+/i, '')
    .replace(/Supplement facts|Serving Size:?\s*[\d.,]*\s*(Level |Rounded )?(Vegan |Veggie |Vegetarian )?(Capsules?|Softgels?|Tablets?|Scoops?|Caps)?(\s*\([^)]*\))?|Visit manufacturer.*$/gi, ' ')
    .replace(/Amount Per \w+|% ?Daily Value|%DV|Daily Value[^.]*|not established|Calories \d+|[†*‡]/gi, ' ')
    .replace(S.activeRe, ' ').replace(/\(as|\(|\)|®|™|\d[\d.,]*\s*(mg|mcg|g|grams|IU)?|\bas\b/gi, ' ')).slice(0, 40);
  S.status = () => ({ done: S.done, total: S.total, left: S.queue.length });
  S.list = (from = 0, n = 15) => Object.entries(S.det).slice(from, from + n).map(([p, d], i) => d.error
    ? `${from + i}|ERR|${p.split('/').pop()}`
    : `${from + i}|${d.discontinued ? '410' : ''}${d.itested?.length ? 'iT' : ''}${d.ref ? 'REF' : ''}${d.p65 ? 'P65' : d.p65mention ? 'P65?' : ''}${d.availability === 'OutOfStock' ? 'OOS' : ''}|${d.price ?? ''} ${d.currency || ''}|${d.reviews ?? ''}|${(d.title || '').slice(0, 40)}|${S.rest(d.facts)}`).join('\n');
  S.get = (p) => S.det[p];
  return 'ihProducts ready';
})();
