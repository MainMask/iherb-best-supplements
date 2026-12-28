// Tests for the parsing rules in scripts/browser/*.js. Run: node scripts/test_browser.js (from the skill folder).
// Real phrases and names from past runs; no network and no browser needed.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const src = (f) => fs.readFileSync(path.join(__dirname, 'browser', f), 'utf8');
const load = (f, extra = {}) => { const c = { ...extra }; c.window = c; vm.createContext(c); vm.runInContext(src(f), c); return c; };
let n = 0;
const test = (name, fn) => { fn(); n += 1; console.log('ok -', name); };

const { ihCatalog } = load('catalog.js');
const cls = (t, o) => { const r = ihCatalog.classify(t, o); return r.excluded ? 'excluded' : r.flavored ? 'flavored' : 'cand'; };

test('catalog: creatine powder', () => {
  const o = { format: 'powder' };
  assert.equal(cls('Thorne, Creatine, 2 lb (900 g)', o), 'cand');
  assert.equal(cls('NOW Foods, Creatine Monohydrate, 2.2 lbs (1 kg)', o), 'cand');
  assert.equal(cls('NOW Foods, Creatine, 750 mg, 120 Veg Capsules', o), 'excluded');
  assert.equal(cls('X, Creatine Monohydrate, Fruit Punch, 300 g', o), 'flavored');
  assert.equal(cls('X, Creatine + HMB, 300 g', o), 'excluded');
});
test('catalog: capsules keep softgels and gelcaps', () => {
  const o = { format: 'capsules' };
  assert.equal(cls("Doctor's Best, L-Theanine with Suntheanine, 150 mg, 90 Veggie Caps", o), 'cand');
  assert.equal(cls('Sports Research, Suntheanine, 200 mg, 120 Softgels', o), 'cand');
  assert.equal(cls('X, L-Theanine Powder, 1 oz', o), 'excluded');
});
test('catalog: fish oil', () => {
  const o = { format: 'capsules', flavored: true, keep: 'EPA & DHA', exclude: 'krill|algae|algal|cod liver|flax' };
  assert.equal(cls('Thorne, Super EPA, 180 GelCaps', o), 'cand');
  assert.equal(cls('Nordic Naturals, Ultimate Omega®, Lemon, 180 Soft Gels', o), 'cand');
  assert.equal(cls('Solgar, Omega 3, EPA & DHA, Triple Strength, 950 mg, 100 Softgels', o), 'cand');
  assert.equal(cls('Carlson, Wild Caught Super Omega-3 Gems®, 100 + 30 Soft Gels', o), 'cand');
  assert.equal(cls('Nordic Naturals, Ultimate Omega® + CoQ10, Lemon, 60 Soft Gels', o), 'excluded');
  assert.equal(cls('Sports Research, Omega-3 Krill Oil, 60 Softgels', o), 'excluded');
  assert.equal(cls('Nordic Naturals, Omega-3, Lemon, 16 fl oz (473 ml)', o), 'excluded');
});
test('catalog: wrong format is an error, output chunks fit the tool limit', () => {
  assert.throws(() => ihCatalog.classify('X', { format: 'pills' }));
  const c = ihCatalog.chunks(Array(60).fill('x'.repeat(100)));
  assert.ok(c.every((x) => x.length <= 1000) && c.join('\n').length === 60 * 101 - 1);
});

const { ihProducts } = load('products.js');
test('products: Prop 65 warning vs a bare mention', () => {
  const p = (t) => { const r = ihProducts.prop65(t); return r.p65 ? 'P65' : r.mention ? 'P65?' : ''; };
  assert.equal(p('Consuming this product can expose you to chemicals including Arsenic, which is known to the State of California to cause cancer'), 'P65');
  assert.equal(p('Notice to California Consumers: Consuming this product can expose you to chemicals including lead'), 'P65');
  assert.equal(p('Warnings Prop 65 - Reproductive harm. Keep out of reach'), 'P65');
  assert.equal(p('WARNING: Cancer and Reproductive Harm - www.P65Warnings.ca.gov/food'), 'P65');
  assert.equal(p('Warnings Reproductive harm. Prop 65. Keep out of reach'), 'P65');
  assert.equal(p('WARNING: Cancer and Reproductive Harm (Proposition 65)'), 'P65');
  assert.equal(p('Supports women through every reproductive stage. Prop 65 compliant.'), 'P65?');
  assert.equal(p('This product is PCB tested and guaranteed to be within Proposition 65 limits.'), 'P65?');
  assert.equal(p('Keep out of reach of children.'), '');
});

test('products: regional price, currency and stock', () => {
  const ld = JSON.stringify({ '@type': 'Product', offers: { price: '5896.30', priceCurrency: 'RUB', availability: 'https://schema.org/OutOfStock' } });
  const o = ihProducts.offer(['{"@type":"BreadcrumbList"}', 'not json', ld]);
  assert.deepEqual({ ...o }, { price: 5896.3, currency: 'RUB', availability: 'OutOfStock' });
  assert.equal(ihProducts.offer([]).price, null);
});

test('products: iTested report links; an empty list is only a badge', () => {
  const url = 'https://cloudinary.images-iherb.com/image/upload/f_auto,q_auto:eco/images/cgn/cgn01180/l/211.jpg';
  assert.deepEqual([...ihProducts.itested(JSON.stringify([url]))], [url]);
  for (const raw of ['[]', '', null, 'not json', '{}']) assert.equal(ihProducts.itested(raw).length, 0);
});

const reg = load('registries.js');
test('registries: FDA page that did not load is not "no letters"', () => {
  assert.equal(reg.ihFDAok(true, '"Theralogix"', 'Theralogix'), true);
  assert.equal(reg.ihFDAok(true, undefined, 'Theralogix'), false); // a block or error page
  assert.equal(reg.ihFDAok(false, '"Theralogix"', 'Theralogix'), false);
});
test('registries: IFOS brand list is complete only when it stops growing', () => {
  let s = { count: 0, idle: 0, done: false };
  const run = (count, ticks) => { for (let i = 0; i < ticks; i++) s = reg.ihIFOSstep(s, count); };
  run(0, 30); assert.equal(s.done, false); // nothing loaded yet
  run(264, 10); assert.equal(s.done, false);
  run(447, 15); assert.equal(s.done, false);
  run(447, 1); assert.equal(s.done, true);
});

const reviews = (chunks, normal) => {
  const ss = normal ? { ihReviewsNormal: normal } : {};
  return load('reviews.js', { sessionStorage: ss, location: { pathname: '/r/x/1' },
    document: { body: { innerText: `Customer reviews (${chunks.length}) ` + chunks.map((c) => `Posted on ${c} Report issue`).join(' ') } } })
    && JSON.parse(ss.ihReviews)['/r/x/1'];
};
test('reviews: normal properties and negations are not complaints', () => {
  const a = reviews(['Dec 17, 2026 Hong Kong Big capsules but no strange smell', 'Dec 7, 2026 Italy A bit fishy burps',
    'Dec 6, 2026 Korea rancid product, the smell of rotten fish'], 'fishy|burps?');
  assert.equal(a.n, 3);
  assert.equal(a.themes.spoiled, 1);
});
test('reviews: "didn\'t work" still counts as no effect', () => {
  assert.equal(reviews(["Dec 7, 2026 Italy It didn't work for me"]).themes.noeffect, 1);
});
test('reviews: neutral and good taste is not a complaint', () => {
  const a = reviews(['Dec 7, 2026 Italy The taste is good', 'Dec 6, 2026 Korea tasteless, dissolves well', 'Dec 5, 2026 Japan no bitter taste',
    'Dec 4, 2026 Oman does not dissolve', 'Dec 3, 2026 Spain awful aftertaste', 'Dec 2, 2026 Chile It tastes really bad']);
  assert.equal(a.themes.taste, 3);
  assert.equal(a.ex.filter((e) => e.startsWith('taste:')).length, 3);
});
test('reviews: pinned old reviews above the list are skipped', () => {
  const a = reviews(['Jun 20, 2024 Slovakia best oil, expired never', 'Dec 15, 2026 Oman ok', 'Dec 14, 2026 Oman ok']);
  assert.equal(a.n, 2);
});
console.log(`${n} tests passed`);
