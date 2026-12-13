// Brand checks against government and independent registries. Run the file on a page of the site
// you are checking (fetch works only from the same site), then call the needed function:
//   on oag.ca.gov:   await ihP65('NOW Health Group')       — Prop 65 notices within 5 years
//   on www.fda.gov:  await ihFDA('Thorne Research')        — warning letters
//   on nsfsport.com/certified-products/search-results.php: ihNSF('creatine', 'Thorne|BUBS')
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
    const h = await (await fetch(u)).text();
    if (/no matching records/i.test(h)) return `${company}: 0`;
    const d = new DOMParser().parseFromString(h, 'text/html');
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
  window.ihFDA = async (company) => {
    const u = '/inspections-compliance-enforcement-and-criminal-investigations/compliance-actions-and-activities/warning-letters?search_api_fulltext='
      + encodeURIComponent('"' + company + '"');
    const d = new DOMParser().parseFromString(await (await fetch(u)).text(), 'text/html');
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
  return 'registries ready';
})();
