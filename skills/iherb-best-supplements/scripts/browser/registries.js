// Brand checks against government and independent registries. Run the file on a page of the site
// you are checking (fetch works only from the same site), then call the needed function:
//   on oag.ca.gov:   await ihP65('NOW Health Group')       — Prop 65 notices within 5 years
//   on www.fda.gov:  await ihFDA('Thorne Research')        — warning letters
//   on nsfsport.com/certified-products/search-results.php: ihNSF('creatine', 'Thorne|BUBS')
//   on listings.nsf.org/certified-products-systems?q=NAME (wait 6 s): ihNSFlistings()
//     — all NSF programs: Contents Certified (NSF/ANSI 173), Sport (306), GMP (455-2). One query per page load
//   on certifications.nutrasource.ca/certified-products: ihIFOSload(), poll ihIFOSbrands('carlson|viva') until the
//     first line says COMPLETE (1–2 minutes; before that brands are missing), then await ihIFOS('CRLL', 'omega|epa')
//     — IFOS lots with expiry dates and report links
// "NOT CHECKED" in the output means the page didn't answer as expected: it's not a zero, set null in data.json.
// Search by both the brand and the legal entity / owner (Optimum Nutrition → Glanbia Performance Nutrition,
// Nutricost → eSupplements, MegaFood → FoodState, NOW → NOW Health Group).
// Output is stripped of characters that make the tool hide a line as "cookie data".
(() => {
  const clean = (s) => (s || '').replace(/[^\p{L}\p{N} \/.,;:()-]/gu, ' ').replace(/\s+/g, ' ').trim();

  // California AG database. The name must be in quotes: without them the search matches words
  // separately and returns 20 random recent records. Keep records within 5 years and show
  // the violator — check by eye that it's this brand, not a similar name.
  window.ihP65 = async (company, years = 5) => {
    const u = '/prop65/60-day-notice-search-results?field_prop65_defendant_value=' + encodeURIComponent('"' + company + '"');
    const r = await fetch(u); const h = await r.text();
    if (r.ok && /no matching records/i.test(h)) return `${company}: 0`;
    const d = new DOMParser().parseFromString(h, 'text/html');
    if (!r.ok || !d.querySelector('.views-row')) return `${company}: NOT CHECKED (page didn't load, status ${r.status})`;
    const now = new Date(); const min = new Date(now.getFullYear() - years, now.getMonth(), now.getDate());
    const rows = [...d.querySelectorAll('.views-row')].map((e) => e.textContent.replace(/\s+/g, ' '));
    const recent = rows.map((s) => {
      const dt = (s.match(/Date Filed: (\d\d)\/(\d\d)\/(\d{4})/) || []);
      return { date: dt[0] ? new Date(+dt[3], +dt[1] - 1, +dt[2]) : null, raw: dt[0] ? `${dt[1]}/${dt[2]}/${dt[3]}` : '',
        who: (s.match(/Alleged Violators?: (.*?)(Chemicals?|Source|$)/) || [])[1] || '',
        src: (s.match(/Source: (.*?)(60-Day|Complaint|Settlement|$)/) || [])[1] || '' };
    }).filter((x) => x.date && x.date >= min);
    return `${company}: total ${rows.length}, within ${years} years ${recent.length}` + (recent.length ? '\n  '
      + recent.slice(0, 8).map((x) => clean(`${x.raw} | ${x.who.slice(0, 60)} | ${x.src.slice(0, 50)}`)).join('\n  ') : '');
  };

  // FDA warning letters: full-text search in quotes, the table comes as HTML.
  // Letters for adulteration, banned ingredients, CGMP violations count; marketing-only letters don't.
  window.ihFDAok = (ok, field, company) => !!ok && (field || '').includes(company);
  window.ihFDA = async (company) => {
    const u = '/inspections-compliance-enforcement-and-criminal-investigations/compliance-actions-and-activities/warning-letters?search_api_fulltext='
      + encodeURIComponent('"' + company + '"');
    const r = await fetch(u); const d = new DOMParser().parseFromString(await r.text(), 'text/html');
    // With no letters the page has no table at all, as an error page does. A working page repeats the query in the search field.
    if (!ihFDAok(r.ok, d.querySelector('[name="search_api_fulltext"]')?.getAttribute('value'), company)) {
      return `${company}: NOT CHECKED (page didn't load, status ${r.status})`;
    }
    const rows = [...d.querySelectorAll('table tbody tr')].map((r) => clean(r.textContent).slice(0, 160))
      .filter((s) => s && !/no matching|no data/i.test(s));
    return `${company}: ${rows.length}` + (rows.length ? '\n  ' + rows.slice(0, 6).join('\n  ') : '');
  };

  // The NSF Certified for Sport registry returns the whole list on one page. Find lines with the substance
  // and brand; check Package Size and lots in the record card: ihNSFcard(name).
  window.ihNSF = (substance, brandsRe) => {
    const L = document.body.innerText.split('\n').map((s) => s.trim()).filter(Boolean);
    const re = new RegExp(brandsRe, 'i'); const sub = new RegExp(substance, 'i'); const out = [];
    for (let i = 0; i < L.length - 1; i++) if (sub.test(L[i]) && re.test(L[i] + ' ' + L[i + 1])) out.push(clean(`${L[i]} / ${L[i + 1]}`));
    return out.join('\n') || 'no records';
  };
  window.ihNSFcard = async (titleRe, brandRe) => {
    const a = [...document.querySelectorAll('a')].filter((x) => new RegExp(titleRe, 'i').test(x.innerText)
      && new RegExp(brandRe, 'i').test(x.closest('tr, li, div')?.innerText || ''));
    const out = [];
    for (const x of a.slice(0, 4)) {
      const t = new DOMParser().parseFromString(await (await fetch(x.href)).text(), 'text/html').body.textContent.replace(/\s+/g, ' ');
      out.push(clean(`${x.innerText.trim().slice(0, 50)} :: ${(t.match(/Brand.{0,350}/) || [''])[0]}`));
    }
    return out.join('\n') || 'no records';
  };
  // NSF listings: the old info.nsf.org no longer opens (certificate error, December 2026).
  window.ihNSFlistings = () => {
    const t = document.body.innerText.replace(/\s+/g, ' ');
    if (/couldn.t show results|No Records Found/i.test(t)) return ['0 results'];
    const i = t.search(/\d+ result\(s\) found/); if (i < 0) return ['not loaded yet: wait and repeat'];
    const s = clean(t.slice(i).split(/To see which products have had/)[0]).slice(0, 4500);
    return s.match(/.{1,950}/g);
  };

  // IFOS registry (fish oils). The brand list loads on scrolling; brand and product pages are plain HTML.
  // Loading is complete when the number of brands hasn't grown for 15 ticks (about 14 s); then scrolling stops,
  // otherwise it slows down the requests of ihIFOS.
  window.ihIFOSstep = (s, count) => {
    const idle = count > 0 && count === s.count ? s.idle + 1 : 0;
    return { count, idle, done: idle >= 15 };
  };
  const brandLinks = () => new Set([...document.querySelectorAll('a[href*="brand?id="]')].map((a) => a.href.split('id=')[1])).size;
  window.ihIFOSload = () => {
    clearInterval(window.ihIFOSt);
    window.ihIFOSs = { count: 0, idle: 0, done: false };
    window.ihIFOSt = setInterval(() => {
      window.ihIFOSs = ihIFOSstep(window.ihIFOSs, brandLinks());
      if (window.ihIFOSs.done) { clearInterval(window.ihIFOSt); return; }
      window.scrollTo(0, document.body.scrollHeight); setTimeout(() => window.scrollBy(0, -600), 300);
    }, 900);
    return 'loading: poll ihIFOSbrands() until COMPLETE';
  };
  window.ihIFOSbrands = (re = '.') => {
    const m = {};
    document.querySelectorAll('a[href*="brand?id="]').forEach((a) => { const n = a.textContent.trim(); if (n) m[a.href.split('id=')[1]] = n; });
    return [`${Object.keys(m).length} brands, ${window.ihIFOSs?.done ? 'COMPLETE' : 'STILL LOADING: a missing brand means nothing yet'}`, ...Object.entries(m).filter(([, n]) => new RegExp(re, 'i').test(n)).map(([k, n]) => `${k} ${n}`)];
  };
  window.ihIFOS = async (brandId, productRe = '.') => {
    const page = async (u) => new DOMParser().parseFromString(await (await fetch(u)).text(), 'text/html');
    const d = await page('/certified-products/brand?id=' + brandId); const out = [];
    const ps = new Map([...d.querySelectorAll('a[href*="product?id="]')].map((a) => [a.getAttribute('href').split('id=')[1], a.textContent.trim()]).filter(([, n]) => n));
    for (const [id, name] of ps) {
      if (!new RegExp(productRe, 'i').test(name)) continue;
      const x = await page('/certified-products/product?id=' + id);
      // #ReportIfos — IFOS only: the same page may also hold krill (IKOS), algae or non-GMO reports.
      const lots = [...x.querySelectorAll('#ReportIfos option')].filter((o) => /pdf/i.test(o.value));
      // The date in brackets is the lot's EXPIRY date, not the test date.
      out.push(clean(`${id} ${name}: lots ${lots.length}`) + (lots.length ? ` | ${clean(lots[0].textContent)} | andi.nutrasource.ca/files/${lots[0].value}` : ' | no IFOS reports'));
    }
    return out.length ? out : ['no products'];
  };
  return 'registries ready';
})();
