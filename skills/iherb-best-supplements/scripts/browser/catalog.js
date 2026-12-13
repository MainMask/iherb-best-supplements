// iHerb category catalog: all pages, name, link, rating, labeled review count, availability.
// Usage: run the whole file via javascript_tool on any page of the same iHerb site
// (a regional version works), then:
//   ihCatalog.start('creatine')      — starts collecting in the background and returns 'started' at once
//   ihCatalog.status()               — pages and listings collected so far; done=true at the end
//   ihCatalog.list(0, 20, 'cand')    — short candidate lines (20 at a time, output gets truncated)
//   ihCatalog.json('cand')           — candidates as JSON for saving (print in parts via list)
// The candidate filter drops other forms and formats by name — a first pass only:
// review the dropped ones via list(0, 20, 'excluded') and check Supplement Facts with products.js.
(() => {
  const S = window.ihCatalog = window.ihCatalog || {};
  S.items = S.items || [];
  S.pages = 0; S.done = false; S.error = null;

  // Match on word boundaries, otherwise "hydration" catches "monohydrate" and "with" catches "Made with Creapure®".
  S.excludeRe = /\b(capsules?|caplets?|tablets?|softgels?|gumm(y|ies)|chews?|chewable|liquid|drops|shots?|patch(es)?|stick packs?|packets?)\b|\bHCl\b|kre-alkalyn|buffered|ethyl ester|nitrate|chelate|liposomal|pre-?workout|protein|collagen|electrolytes?|\bhydration\b|\bbcaa\b|\beaa\b|\bhmb\b|\bplus\b|\+|&/i;
  S.flavorRe = /strawberr|lemon|raspberr|razz|\braz\b|punch|mango|pineapple|orange|grape|cherry|berry|watermelon|apple|peach|\blime\b|cola|candy|tropical|blue|pink|citrus|fruit|kiwi|vanilla|chocolate|cotton|sour|rainbow|melon|guava|passion|cream|coconut/i;

  const abs = (h) => (h || '').replace(/^https?:\/\/[^/]+/, '');
  const fetchT = async (u, ms = 20000) => {
    const c = new AbortController(); const t = setTimeout(() => c.abort(), ms);
    try { const r = await fetch(u, { signal: c.signal }); return await r.text(); } finally { clearTimeout(t); }
  };

  S.parse = (html, page) => {
    const d = new DOMParser().parseFromString(html, 'text/html');
    return [...d.querySelectorAll('.product-cell-container')].map((c) => {
      const a = c.querySelector('a.absolute-link, a.product-link');
      const rc = c.querySelector('.rating-count')?.getAttribute('title') || '';
      const m = rc.match(/([\d.]+)\/5 - ([\d,]+)/);
      return {
        page, title: a?.title || '', path: abs(a?.getAttribute('href')),
        rating: m ? +m[1] : null, reviews: m ? +m[2].replace(/,/g, '') : 0,
        oos: /notify me|out of stock|coming on/i.test(c.textContent || ''),
      };
    }).filter((x) => x.path);
  };

  S.start = (category, maxPages = 40) => {
    S.items = []; S.pages = 0; S.done = false; S.error = null;
    (async () => {
      try {
        for (let p = 1; p <= maxPages; p++) {
          const rows = S.parse(await fetchT(`/c/${category}?p=${p}`), p);
          if (!rows.length) break;
          S.items.push(...rows); S.pages = p;
        }
      } catch (e) { S.error = String(e); }
      const seen = new Set();
      S.items = S.items.filter((x) => !seen.has(x.path) && seen.add(x.path));
      for (const x of S.items) {
        x.excluded = S.excludeRe.test(x.title);
        x.flavored = !/unflavou?red/i.test(x.title) && S.flavorRe.test(x.title);
      }
      S.done = true;
    })();
    return 'started';
  };

  S.group = (g) => S.items.filter((x) =>
    g === 'cand' ? !x.excluded && !x.flavored : g === 'excluded' ? x.excluded : g === 'flavored' ? x.flavored : true);
  S.status = () => ({ done: S.done, pages: S.pages, items: S.items.length, error: S.error,
    cand: S.group('cand').length, excluded: S.group('excluded').length, flavored: S.group('flavored').length });
  S.list = (from = 0, n = 20, g = 'cand') => S.group(g).sort((a, b) => a.title.localeCompare(b.title))
    .slice(from, from + n).map((x, i) => `${from + i}|${x.oos ? 'OOS' : ''}|${x.reviews}|${x.title.slice(0, 70)}`).join('\n');
  S.json = (g = 'cand') => JSON.stringify(S.group(g));
  return 'ihCatalog ready';
})();
