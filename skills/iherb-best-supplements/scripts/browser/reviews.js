// iHerb 1–3★ reviews: complaint themes per product. Reviews are loaded by the page script, so
// fetch doesn't see them — open the page in the browser and parse the text after it loads.
// Steps for each finalist:
//   1. navigate to /r/{path}/{ID}?sort=2&ratings=1&ratings=2&ratings=3&isshowtranslated=true&p=1
//   2. wait 3 s; on the first page run this whole file, on later pages one line
//      eval('(' + sessionStorage.ihReviewsSrc + ')()')   (the file saves itself to sessionStorage)
//   3. same for p=2 (20 reviews are usually enough); move on to the next product
// Summary: ihReviewsSummary() — after running the file on any page of the same site.
// Before the first page set the substance's normal properties as a regex (SKILL.md table), e.g. for fish oil:
//   sessionStorage.ihReviewsNormal = 'fishy|burps?|reflux|(big|large|huge) (capsules?|pills?|softgels?)'
// These phrases are removed before the theme search, and so are negations ("no strange smell").
// Results accumulate in sessionStorage.ihReviews and survive navigation. Reset: sessionStorage.removeItem('ihReviews').
// Themes are only a hint: confirm each by reading the examples (ex); keywords give false matches.
// For data.json: "low total" → low_reviews_total, "read" → low_reviews_read; themes → complaint_themes
// only after reading the examples, counting the reviews that really say it. noeffect and taste are
// usually normal properties of the substance — drop them if the SKILL.md table lists them.
// Theme names match score.py: serious fake/foreign/spoiled/seal/underfill, minor side/taste/noeffect/other.
// Normal properties of the substance (table in SKILL.md, Parameters) are not penalized.
function ihReviewsRun() {
  const THEMES = {
    fake: /fake|counterfeit|not original|not genuine|different (packaging|label) than/i,
    underfill: /half (full|empty)|weighed|weighs only|less than (stated|claimed|the label)|underfill|only \d+ ?g\b/i,
    spoiled: /expired|spoil|mou?ld|rotten|rancid|oxidi[sz]ed|(bad|awful|strange) smell|smells? (bad|awful|strange|weird|off|rancid)|ammonia/i,
    foreign: /foreign|particles?|black (spots?|specks?)|insect|hair in/i,
    seal: /seal (was )?(broken|missing|open)|damaged|leak/i,
    side: /stomach|bloat|diarr|nause|acne|hair loss|headache|cramp|kidney|rash|allerg|palpitat|insomnia/i,
    taste: /(bad|awful|terrible|horrible|nasty|disgusting|unpleasant|strange|weird|chemical|metallic) (after)?taste|not (a )?(good|nice|pleasant|great) taste|tastes? (is |was |really |very |so |too )*(bad|awful|terrible|horrible|nasty|disgusting|unpleasant|strange|weird)|bitter|gritty|sandy|(not|n.?t|never|hard to|poorly|barely) (fully |completely |really |even )?dissolv|clump/i,
    noeffect: /no (effect|result)|didn.?t (work|notice|feel)|useless/i,
  };
  const normal = sessionStorage.ihReviewsNormal ? new RegExp(sessionStorage.ihReviewsNormal, 'gi') : null;
  // "Rancid" stays a complaint even next to a normal word: "rancid fishy taste".
  const themeText = (c, theme) => {
    let x = normal ? c.replace(normal, ' ') : c;
    if (['spoiled', 'foreign', 'seal', 'side'].includes(theme)) {
      x = x.replace(/\b(no|not|without|never|don'?t|doesn'?t|didn'?t|isn'?t|wasn'?t)\b[^.!?,;]{0,35}/gi, ' ');
    }
    if (theme === 'taste') x = x.replace(/\b(no|not|without|never|don'?t|doesn'?t|isn'?t|wasn'?t) (\w+ ){0,2}((after)?taste|bitter\w*|clump\w*|gritty|sandy)/gi, (s) => (/\b(good|nice|pleasant|great)\b/i.test(s) ? s : ' '));
    return x;
  };
  // iHerb pins one or two popular old reviews above the filtered list, often with 5 stars: skip them.
  const dropPinned = (cs) => {
    const day = (c) => Date.parse((c.match(/^\w{3} \d{1,2},? \d{4}/) || [''])[0]);
    let k = 0;
    while (k < 2 && k + 1 < cs.length && cs.slice(k + 1).some((c) => day(c) > day(cs[k]))) k++;
    return cs.slice(k);
  };
  const t = document.body.innerText.replace(/\s+/g, ' ');
  const key = location.pathname;
  const out = { page: key.split('/').pop(), ok: /^\/r\//.test(key) };
  if (out.ok) {
    const total = (t.match(/Customer reviews \(([\d,]+)\)/) || [])[1] || '0';
    const chunks = dropPinned(t.split(/Posted on /).slice(1).map((c) => c.split(/Disclaimer|Report issue/)[0].trim()));
    const acc = JSON.parse(sessionStorage.ihReviews || '{}');
    const a = acc[key] || { total, n: 0, themes: {}, ex: [], seen: [] };
    for (const c of chunks) {
      const sig = c.slice(0, 60);
      if (a.seen.includes(sig)) continue; // rerunning on the same page doesn't double the count
      a.seen.push(sig); a.n++;
      for (const [k, re] of Object.entries(THEMES)) {
        if (re.test(themeText(c, k))) {
          a.themes[k] = (a.themes[k] || 0) + 1;
          if (a.ex.filter((e) => e.startsWith(`${k}:`)).length < 6) a.ex.push(`${k}: ${c.replace(/^\w{3} \d+ \d{4} /, '').slice(0, 160)}`);
        }
      }
    }
    acc[key] = a; sessionStorage.ihReviews = JSON.stringify(acc);
    Object.assign(out, { total, n: a.n, themes: a.themes });
  }
  window.ihReviewsSummary = (withExamples = false) => Object.entries(JSON.parse(sessionStorage.ihReviews || '{}'))
    .map(([k, v]) => `${k.split('/').pop()} | low total ${v.total} | read ${v.n} | ${JSON.stringify(v.themes)}`
      + (withExamples ? '\n  ' + v.ex.map((e) => e.replace(/[^\p{L}\p{N} .,:;!?'()%-]/gu, ' ')).join('\n  ') : ''))
    .join('\n');
  return out;
}
sessionStorage.ihReviewsSrc = ihReviewsRun.toString();
ihReviewsRun();
