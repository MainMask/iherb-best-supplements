// iHerb category catalog: all pages, name, link, rating, labeled review count, availability.
// Usage: run the whole file via javascript_tool on any page of the same iHerb site
// (a regional version works), then:
//   ihCatalog.start('creatine', { format: 'powder' })   — starts in the background, returns 'started' at once
//   ihCatalog.start('omega-3-fish-oil', { format: 'capsules', flavored: true, keep: 'EPA & DHA',
//                    exclude: 'krill|algae|algal|cod liver|flax' })
//   ihCatalog.status()               — pages and listings so far; done=true at the end
//   ihCatalog.list(0, 40, 'cand')    — short candidate lines (an array: one string is cut at 1,000 characters)
//   ihCatalog.search(['legion triton', 'fish oil softgels'])  — site search: products missing from the category
//   ihCatalog.list(0, 40, 'extra')   — what the search found that the category doesn't have
//   ihCatalog.json('cand')           — candidates as JSON for saving
// Options (take them from the category's row in references/presets.md):
//   format   — powder / capsules (veggie caps, softgels and gelcaps are the same format) / tablets / any (default)
//   exclude  — regex: extra words that mean another form or a blend in this category
//   keep     — regex: phrases that must not count as a blend ('EPA & DHA', 'with Creapure')
//   flavored — true if flavor is normal for the category; otherwise flavored listings go to 'flavored'
// The filter works by name — a first pass only: look through 'excluded' and check Supplement Facts
// with products.js.
(() => {
  const S = window.ihCatalog = window.ihCatalog || {};
  S.items = S.items || []; S.extra = S.extra || [];
  S.pages = 0; S.done = false; S.error = null;

  // Match on word boundaries, otherwise "hydration" catches "monohydrate" and "with" catches "Made with Creapure®".
  const W = {
    powder: 'powder', softgel: 'soft ?-?gels?', capsule: '(veg(gie|etarian|an)? ?)?cap(sule)?s?|vcaps?|gelcaps?',
    tablet: 'tablets?|caplets?', chew: 'gumm(y|ies)|chews?|chewables?|lozenges?',
    liquid: 'liquid|drops|shots?|spray|fl\\.? ?oz', pack: 'stick packs?|packets?|patch(es)?',
  };
  const DROP = {
    powder: ['softgel', 'capsule', 'tablet', 'chew', 'liquid', 'pack'],
    capsules: ['powder', 'tablet', 'chew', 'liquid', 'pack'],
    tablets: ['powder', 'softgel', 'capsule', 'chew', 'liquid', 'pack'],
    any: ['chew'],
  };
  // Blends and other forms common to most categories.
  const COMMON = /\bHCl\b|kre-alkalyn|buffered|ethyl ester|nitrate|chelate|liposomal|pre-?workout|protein|collagen|electrolytes?|\bhydration\b|\bbcaa\b|\beaa\b|\bhmb\b|\bplus\b|\+|&/i;
  const FLAVOR = /strawberr|lemon|raspberr|razz|\braz\b|punch|mango|pineapple|orange|grape|cherry|berry|watermelon|apple|peach|\blime\b|cola|candy|tropical|blue|pink|citrus|fruit|kiwi|vanilla|chocolate|cotton|sour|rainbow|melon|guava|passion|cream|coconut/i;

  S.classify = (title, opts = {}) => {
    const fmt = opts.format || 'any';
    if (!DROP[fmt]) throw new Error(`format: ${Object.keys(DROP).join(' / ')}`);
    // "100 + 30 Soft Gels" is a package size, not a blend.
    const t = (opts.keep ? title.replace(new RegExp(opts.keep, 'gi'), ' ') : title).replace(/\b\d+ ?\+ ?\d+\b/g, ' ');
    const words = new RegExp(`\\b(${DROP[fmt].map((k) => W[k]).join('|')})\\b`, 'i');
    const excluded = words.test(t) || COMMON.test(t) || (!!opts.exclude && new RegExp(opts.exclude, 'i').test(t));
    return { excluded, flavored: !opts.flavored && !/unflavou?red/i.test(t) && FLAVOR.test(t) };
  };

  const abs = (h) => (h || '').replace(/^https?:\/\/[^/]+/, '').replace(/\?.*$/, '');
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
  const uniq = (rows) => { const seen = new Set(); return rows.filter((x) => !seen.has(x.path) && seen.add(x.path)); };

  S.start = (category, opts = {}, maxPages = 40) => {
    S.classify('', opts); // a wrong option fails here, not after the whole catalog
    S.items = []; S.extra = []; S.pages = 0; S.done = false; S.error = null; S.opts = opts;
    (async () => {
      try {
        for (let p = 1; p <= maxPages; p++) {
          const rows = S.parse(await fetchT(`/c/${category}?p=${p}`), p);
          if (!rows.length) break;
          S.items.push(...rows); S.pages = p;
        }
      } catch (e) { S.error = String(e); }
      S.items = uniq(S.items).map((x) => Object.assign(x, S.classify(x.title, opts)));
      S.done = true;
    })();
    return 'started';
  };

  // A category can miss products that iHerb sells (Legion Triton wasn't in the fish oil category).
  // Search by the substance and by names from independent rankings and registries. Run after start() is done.
  S.search = (queries, pages = 2) => {
    if (!S.done) return 'wait: the category is still loading';
    S.done = false;
    (async () => {
      const have = new Set(S.items.map((x) => x.path.split('/').pop()));
      try {
        for (const q of queries) for (let p = 1; p <= pages; p++) {
          const rows = S.parse(await fetchT(`/search?kw=${encodeURIComponent(q)}&p=${p}`), p);
          if (!rows.length) break;
          S.extra.push(...rows.filter((x) => !have.has(x.path.split('/').pop())));
        }
      } catch (e) { S.error = String(e); }
      S.extra = uniq(S.extra).map((x) => Object.assign(x, S.classify(x.title, S.opts)));
      S.done = true;
    })();
    return 'started';
  };

  S.group = (g) => (g === 'extra' ? S.extra.filter((x) => !x.excluded) : S.items.filter((x) =>
    g === 'cand' ? !x.excluded && !x.flavored : g === 'excluded' ? x.excluded : g === 'flavored' ? x.flavored : true));
  S.status = () => ({ done: S.done, pages: S.pages, items: S.items.length, error: S.error,
    cand: S.group('cand').length, excluded: S.group('excluded').length, flavored: S.group('flavored').length,
    extra: S.group('extra').length });
  // One string in the tool output is cut at 1,000 characters, an array of strings isn't.
  S.chunks = (lines, max = 950) => lines.reduce((o, l) => {
    if (o.length && o[o.length - 1].length + l.length < max) o[o.length - 1] += '\n' + l; else o.push(l);
    return o;
  }, []);
  S.list = (from = 0, n = 40, g = 'cand') => S.chunks(S.group(g).sort((a, b) => a.title.localeCompare(b.title))
    .slice(from, from + n).map((x, i) => `${from + i}|${x.oos ? 'OOS' : ''}|${x.reviews}|${x.path.split('/').pop()}|${x.title.slice(0, 90)}`));
  S.json = (g = 'cand') => JSON.stringify(S.group(g));
  return 'ihCatalog ready';
})();
