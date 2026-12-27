#!/usr/bin/env python3
"""Scoring for an iHerb supplement top (stage 4 of the iherb-best-supplements skill).

Usage:
  python3 scripts/score.py data.json [--year 2026] [--shortlist N] [--compare "Brand A" "Brand B"]
  --year N      — current year for brand and test age (defaults to the system date;
                  may also be given as the second positional argument: score.py data.json 2026).
  --shortlist N — first pass: ranks brands without the Brand criterion (its weight is spread
                  proportionally over the others) and prints N finalists whose brand data must
                  be collected. The brands section may be left empty for this.
  --compare A B — break down the total difference between two brands by criterion
                  (contribution = score difference × weight). Uses each brand's best version.

data.json:
{
  "date": "2026-12-12",              # run date (for brand check age)
  "currency": "USD",                 # optional: one currency for the whole file. Another iHerb region —
                                     # its currency (RUB, AMD …); never mix or convert
  "limits": {"magnesium": 350},      # optional: adult upper limits per day for nutrients in label_daily
                                     # (same units; the source goes to the output)
  "items": [                         # products that passed the filter (stage 2)
    {
      "name": "Doctor's Best Suntheanine 150 mg, 90 caps",
      "brand": "Doctor's Best",      # versions of one brand share one place
      "level": "C",                  # evidence level for the product: A / B / C / D
      "test_year": 2023,             # year of the one-off test behind the level (ConsumerLab,
                                     # Labdoor, COA); omit for current NSF / USP certificates
      "extra_confirmations": 0,      # extra independent confirmations for the product (+5 each)
      "totox": 5.2,                  # oils only, optional: total oxidation from the latest lot report of this
                                     # product. Above 15 the Quality score loses 10; omit if there is no
                                     # report or a flavor makes a high value unreliable (presets.md)
      "reference_raw": true,         # reference raw material (Creapure®, Suntheanine® …)
      "clean_excipients": true,      # no unnecessary excipients

      # Price — raw data; the script computes dose fit and $ per dose itself:
      "price": 21.99,                # current price of the size, no promo codes or in-cart discounts
      "regular_price": 21.99,        # regular price without a sale (if the page shows a discount)
      "price_date": "2026-12-12",    # date of the page copy the price comes from (today for a live page);
                                     # the script flags top-12 prices without a date or older than 14 days
      "units": 90,                   # units (capsules, tablets) per package;
                                     # for powder — total substance in the same units as the dose
      "unit_amount": 150,            # ACTIVE substance per unit from Supplement Facts (mg), not the
                                     # weight of the capsule, salt, oil or extract: EPA+DHA, not fish
                                     # oil; elemental magnesium, not glycinate. Not needed for powder,
                                     # but then "units" is the active substance in the package
      "dose": 200,                   # typical dose in the same units (mg, g)
      "form": "capsule",             # capsule (can't split) / tablet (can split) / powder /
                                     # by_amount — price per amount of the active substance, for
                                     # categories without one exact dose (omega-3: $ per 1 g EPA+DHA):
                                     # dose = that amount, unit_amount = active per unit, same units.
                                     # Nothing is rounded to whole units
      # Instead of these fields you may set "dose_fit" and "price_per_dose" by hand (old format).

      "product": "TherOmega",        # optional: the same value within a brand = the same product in
                                     # different packages, gelatin, coating or flavor. The script keeps
                                     # one row: no Prop 65, then the largest package, then the best score
      "prop65": false,               # Prop 65 on the product itself (iHerb or brand site): the
                                     # product goes after all products without Prop 65 (old name prop65_shown)
      "prop65_retailers": ["Amazon", "VitaminLife"],  # first 5 and picks: other shops that show a Prop 65 warning for
                                     # this exact product. [] — checked, none; missing — not checked.
                                     # Doesn't change the score; from 2 shops on it's never recommended
      "label_daily": {"magnesium": 500},  # optional: nutrients with an upper limit, per day at the full label
                                     # serving; compared with the top-level "limits"
      "rating": 4.6,                 # null if there are no reviews
      "reviews": 4979,
      "low_reviews_total": 156,      # finalists only: number of 1–3★ reviews ("Customer reviews (N)"
                                     # on the filtered reviews page; reviews.js prints it as "low total")
      "low_reviews_read": 20,        # how many of them were read
      "complaint_themes": {"taste": 3},  # finalists only: themes CONFIRMED by reading, count of reviews.
                                     # Serious: fake, foreign, spoiled, seal, underfill.
                                     # Minor: side (beyond normal for the substance), taste, noeffect, other.
                                     # Leave out the substance's normal properties (references/presets.md).
                                     # Read the reviews and found nothing — {} (a missing field means
                                     # "not read yet").
                                     # Old format: "complaints_penalty": 0–5 instead of themes.
      "first_available": "2026-04"   # "First available" from the iHerb page (YYYY-MM); used for
                                     # the "new product" flag, doesn't affect scores
                                     # (few reviews do: see below)
    }
  ],
  "brands": {                        # one record per brand (references/brand-checks.md)
    "Doctor's Best": {
      "checked": "2026-12-12",       # brand check date (from the brand database or today)
      "founded": 1990,               # founding year; null — unknown
      "independent_cert": "lab_pass",# for OTHER products of the brand or the whole line:
                                     # nsf_usp (NSF / USP) +30; lab_pass (public "pass" verdict
                                     # from ConsumerLab / Labdoor) +15;
                                     # informed (Informed Sport / Choice, BSCG) +15 / none
      "gmp_third_party": false,      # manufacturing GMP found in the NSF/ANSI 455, NPA, UL registry
      "manufacturer_disclosed": true,# manufacturer or own manufacturing named with an address
      "public_coa": false,           # public batch COAs for at least some products
      "serious_fda": "none",         # none / old (> 10 years) / recent (≤ 10 years) / null
      "failed_independent_test": false, # failed ConsumerLab / Labdoor etc. test within 5 years / null
      "lab_tests": {"tested": 14, "failed": 1},  # optional, stronger than the flag above: how many of the
                                     # brand's products independent labs picked, and how many failed
      "prop65_actions": false        # within 5 years: Prop 65 on other products, a 60-day notice
                                     # or settlement with the California AG / null
    }
  }
}
Penalty fields (serious_fda, failed_independent_test, prop65_actions): none / false only after
searching; null or a missing field means "unchecked": no penalty, but a warning is printed for
top-12 brands (check and rescore).
failed_independent_test: true without lab_tests counts is 1 failure of 1 test. Products rated below 4.0
with 100+ reviews are excluded automatically (printed). Formulas and weights: references/scoring.md.
The old format (a plain list of products) is accepted too: Brand = 0 for everyone.
Output is in English for the agent; the agent reports in the user's language.
"""
import datetime
import json
import math
import signal
import statistics
import sys

LEVEL_SCORE = {"A": 90, "B": 65, "C": 35, "D": 15}
LEVEL_ORDER = "ABCD"
DOSE_FIT_SCORE = {"exact": 30, "few": 10, "split": 10, "over": 0, "many": 0}
UNITS_EASY = 2              # up to 2 units per dose — full score for convenience
UNITS_FEW = 3               # up to 3 — "few"; more — "many"

BASE_WEIGHTS = {"quality": 40, "brand": 15, "composition": 15, "price": 15, "reviews": 15}
NO_PROOF_WEIGHTS = {"quality": 25, "brand": 20, "composition": 20, "price": 20, "reviews": 15}
NAMES = {"quality": "Quality", "brand": "Brand", "composition": "Composition", "price": "Price",
         "reviews": "Reviews"}

CERT_SCORE = {"nsf_usp": 30, "lab_pass": 15, "informed": 15, "none": 0}
SERIOUS_PENALTY = {"none": 0, "old": 20, "recent": 40}
LAB_PRIOR_FAIL, LAB_PRIOR_N = 0.20, 5   # labs usually fail about one product in five; weight of this prior
LAB_SLOPE, LAB_MAX, LAB_MIN = 150, 15, -30
PENALTY_FIELDS = ("serious_fda", "failed_independent_test", "prop65_actions")

TIE_GAP = 1.5               # "near tie" at place boundaries: a smaller gap is within the method's precision
TOTOX_HIGH = 15             # oils: total oxidation above this (IFOS limit 19.5) lowers Quality...
TOTOX_PENALTY = 10          # ...by this much; one lot's number, so there are no finer steps
PRICE_STALE_DAYS = 14       # price from an older page copy — flagged
TIE_BOUNDARIES = (1, 3, 10)
TEST_STALE = 3              # test older than 3 years — flagged stale
TEST_EXPIRED = 5            # older than 5 years — level D
BRAND_CHECK_DAYS = 180      # brand check older than 6 months — recheck
FEW_REVIEWS = 50            # fewer reviews — flagged: the rating says little
FEW_REVIEWS_MAX = 30        # Reviews score penalty at 0 reviews, fading to 0 at FEW_REVIEWS
NEW_PRODUCT_MONTHS = 12     # on iHerb under a year — "new product"
SMALL_TOP = 5               # fewer brands than this — "small top": medians and the top 3 say little
RATING_FLOOR = 4.0          # below this with many reviews — mass dissatisfaction, excluded
RATING_FLOOR_MIN_REVIEWS = 100
SERIOUS_THEMES = ("fake", "foreign", "spoiled", "seal", "underfill")
MINOR_THEMES = ("side", "taste", "noeffect", "other")
THEME_MIN = 3               # a theme counts from this many reviews
SERIOUS_BASE, SERIOUS_STEP, SERIOUS_CAP = 10, 5, 30
MINOR_BASE, MINOR_STEP, MINOR_CAP = 2, 1, 5
SERIOUS_MANUAL = 5          # serious theme with this many reviews — manual review
RETAILER_WARNINGS = 2       # Prop 65 warnings in this many other shops — never recommended
WEAK_BRAND = 10             # Brand score up to this in the top 10 — flagged, never recommended
LOW_SHARE_FLAG = 1.5        # 1–3★ share this many times above the category median — flag
LOW_SHARE_MIN = 0.10        # ...and at least this share
EPS = 1e-9
CUR = "$"                   # currency label for the output, set from data["currency"]


def clip(x, lo=0.0, hi=100.0):
    return max(lo, min(hi, x))


def brand_of(i):
    return i.get("brand", i["name"])


# ---------- price and dose fit ----------

def units_fit(n):
    """Convenience: how many capsules or tablets make the dose."""
    return "exact" if n <= UNITS_EASY + EPS else "few" if n <= UNITS_FEW + EPS else "many"


def price_and_fit(i, price):
    """(dose fit, $ per dose, note) from raw fields or the old manual fields."""
    if "units" in i and "dose" in i:
        units, dose = float(i["units"]), float(i["dose"])
        form = i.get("form", "capsule")
        if form == "powder":
            return "exact", price * dose / units, "powder"
        if form not in ("capsule", "tablet", "by_amount"):
            sys.exit(f"{i['name']}: form must be capsule / tablet / powder / by_amount, not {form!r}")
        if not i.get("unit_amount"):
            sys.exit(f"{i['name']}: no unit_amount. If the label doesn't state the amount of the active "
                     "substance, the product can't be compared: move it to exclusions")
        u = float(i["unit_amount"])
        if form == "by_amount":
            n = dose / u
            return units_fit(n), price * dose / (units * u), f"{n:.1f} units per {dose:g}"
        per_unit = price / units
        n = dose / u
        if abs(n - round(n)) < EPS and round(n) >= 1:
            k = int(round(n))
            return units_fit(k), per_unit * k, f"{k} units" if k > 1 else "1 unit"
        if form == "tablet" and u > dose and abs(u / dose - round(u / dose)) < EPS:
            return "split", per_unit * dose / u, f"1/{int(round(u / dose))} tablet"
        k = math.ceil(dose / u - EPS)
        return "over", per_unit * k, f"{k} units = {k * u:g} for a dose of {dose:g}"
    if "price_per_dose" not in i:
        sys.exit(f"{i['name']}: needs price + units + unit_amount + dose (or price_per_dose and dose_fit)")
    fit = i.get("dose_fit") or ("exact" if i.get("dose_matches") else "over")
    if fit not in DOSE_FIT_SCORE:
        sys.exit(f"{i['name']}: dose_fit must be one of {', '.join(DOSE_FIT_SCORE)}, not {fit!r}")
    ppd = i["price_per_dose"]
    if price is not None and i.get("price") and price != i["price"]:
        ppd = ppd * price / i["price"]
    return fit, ppd, "manual"


def prepare(items):
    """Adds computed _fit, _ppd, _note and (on sale) _ppd_regular to the products."""
    for i in items:
        fit, ppd, note = price_and_fit(i, i.get("price"))
        i["_fit"], i["_ppd"], i["_note"] = fit, ppd, note
        reg = i.get("regular_price")
        if reg and i.get("price") and reg > i["price"] + EPS:
            i["_ppd_regular"] = price_and_fit(i, reg)[1]
            i["_sale"] = 1 - i["price"] / reg
    return items


# ---------- evidence level ----------

def effective_level(i, year):
    """Level adjusted for one-off test age: > 5 years — D, 3–5 years — flagged."""
    lv = i["level"]
    ty = i.get("test_year")
    if ty and lv in "ABC":
        age = year - ty
        if age > TEST_EXPIRED:
            return "D", f"test {ty} older than {TEST_EXPIRED} years — level {lv} → D"
        if age > TEST_STALE:
            return lv, f"test {ty} is stale ({age} years)"
    return lv, None


def oxidation_penalty(i):
    """A certificate says only "within the limit": an oil close to it isn't as good as a fresh one."""
    t = i.get("totox")
    return TOTOX_PENALTY if t is not None and t > TOTOX_HIGH else 0


def price_date_flag(i, today):
    """Warning about the date of the price, or None."""
    d = i.get("price_date")
    if not d:
        return "no price_date"
    try:
        age = (today - datetime.date.fromisoformat(d)).days
    except ValueError:
        sys.exit(f"{i['name']}: price_date must be YYYY-MM-DD, not {d!r}")
    return f"price from {d} ({age} days old)" if age > PRICE_STALE_DAYS else None


# ---------- brand ----------

def lab_record(b):
    """(tested, failed) or None. A failure known without a report card is one failure of one test."""
    t = b.get("lab_tests")
    if t:
        tested, failed = t.get("tested"), t.get("failed")
        if not isinstance(tested, int) or not isinstance(failed, int) or not 0 <= failed <= tested or not tested:
            sys.exit(f"lab_tests must be {{\"tested\": N, \"failed\": M}} with 0 <= M <= N, N > 0, not {t!r}")
        return tested, failed
    return (1, 1) if b.get("failed_independent_test") else None


def lab_points(b):
    """Share of failures, not the fact of one: a brand tested 46 times will have some. The prior keeps
    a couple of tests from deciding much."""
    r = lab_record(b)
    if not r:
        return 0.0
    rate = (r[1] + LAB_PRIOR_FAIL * LAB_PRIOR_N) / (r[0] + LAB_PRIOR_N)
    return clip(LAB_SLOPE * (LAB_PRIOR_FAIL - rate), LAB_MIN, LAB_MAX)


def unchecked_penalties(b):
    return [f for f in PENALTY_FIELDS if b.get(f) is None and not (f == "failed_independent_test" and b.get("lab_tests"))]


def brand_score(b, year):
    """Brand score 0–100 and flags. No data on positives = no points; null penalty = unchecked."""
    founded = b.get("founded")
    age = (year - founded) if founded else None
    history = 20 if age is not None and age >= 10 else 10 if age is not None and age >= 5 else 0
    cert = b.get("independent_cert") or "none"
    if cert not in CERT_SCORE:
        sys.exit(f"independent_cert must be nsf_usp / lab_pass / informed / none, not {cert!r}")
    serious = b.get("serious_fda")
    if serious is not None and serious not in SERIOUS_PENALTY:
        sys.exit(f"serious_fda must be none / old / recent / null, not {serious!r}")
    lab = lab_points(b)
    cert_points = 0 if cert == "lab_pass" and lab_record(b) else CERT_SCORE[cert]
    plus = history + max(cert_points, lab) + (15 if b.get("gmp_third_party") else 0) \
        + (10 if b.get("manufacturer_disclosed") else 0) + (25 if b.get("public_coa") else 0)
    minus = SERIOUS_PENALTY.get(serious or "none", 0) + max(0.0, -lab) \
        + (15 if b.get("prop65_actions") else 0)
    verifiable = cert != "none" or b.get("gmp_third_party") or b.get("manufacturer_disclosed") \
        or b.get("public_coa")
    flags = []
    if age is None:
        flags.append("age unknown")
    elif age < 5:
        flags.append(f"young brand ({age} years)")
    if not verifiable:
        flags.append("unverifiable: no certificates, manufacturer or COA")
    unchecked = unchecked_penalties(b)
    if unchecked:
        flags.append("penalties unchecked: " + ", ".join(unchecked))
    return clip(plus - minus), age, flags


def stale_check(b, today):
    """Days since the brand was checked (None — no date)."""
    c = b.get("checked")
    if not c:
        return None
    try:
        return (today - datetime.date.fromisoformat(c)).days
    except ValueError:
        sys.exit(f"checked must be a YYYY-MM-DD date, not {c!r}")


# ---------- reviews: rating floor, complaints, low-review share ----------

def rating_floor(items):
    """Splits products into (kept, excluded): rated below 4.0 with 100+ reviews are excluded."""
    keep, out = [], []
    for i in items:
        bad = i["rating"] is not None and i["rating"] < RATING_FLOOR - EPS and i["reviews"] >= RATING_FLOOR_MIN_REVIEWS
        (out if bad else keep).append(i)
    return keep, out


def complaint_penalty(i):
    """(penalty for the Reviews score, flags). Uses complaint_themes or the old complaints_penalty."""
    themes = i.get("complaint_themes")
    if themes is None:
        return float(i.get("complaints_penalty", 0)), []
    unknown = set(themes) - set(SERIOUS_THEMES) - set(MINOR_THEMES)
    if unknown:
        sys.exit(f"{i['name']}: unknown complaint themes {sorted(unknown)}; "
                 f"allowed: {', '.join(SERIOUS_THEMES + MINOR_THEMES)}")
    serious = sum(SERIOUS_BASE + SERIOUS_STEP * (c - THEME_MIN)
                  for t, c in themes.items() if t in SERIOUS_THEMES and c >= THEME_MIN)
    minor = sum(MINOR_BASE + MINOR_STEP * (c - THEME_MIN)
                for t, c in themes.items() if t in MINOR_THEMES and c >= THEME_MIN)
    flags = [f"{t} ×{c} — MANUAL REVIEW: ask the user whether to keep it in the top"
             for t, c in themes.items() if t in SERIOUS_THEMES and c >= SERIOUS_MANUAL]
    return min(serious, SERIOUS_CAP) + min(minor, MINOR_CAP), flags


def few_reviews_penalty(i):
    """Little data is a minus, not a neutral rating. The Bayesian rating alone gives a product with
    a dozen reviews the category mean, as good as one with thousands."""
    return FEW_REVIEWS_MAX * max(0.0, 1 - i["reviews"] / FEW_REVIEWS)


def low_share(i):
    lt = i.get("low_reviews_total")
    return lt / i["reviews"] if lt is not None and i["reviews"] else None


# ---------- criteria and ranking ----------

def brand_representatives(items):
    """One version per brand — the one with most reviews (for the C and m baselines)."""
    best = {}
    for i in items:
        if not i["reviews"] or i["rating"] is None:
            continue                # no reviews — no rating to average
        b = brand_of(i)
        if b not in best or i["reviews"] > best[b]["reviews"]:
            best[b] = i
    return list(best.values())


def retailer_flag(i):
    """Prop 65 warnings for this product in other shops, or None. iHerb and the brand site can be silent
    while several shops warn (NOW Calcium & Magnesium, December 2026)."""
    shops = i.get("prop65_retailers")
    if not shops:
        return None
    if not isinstance(shops, list):
        sys.exit(f"{i['name']}: prop65_retailers must be a list of shops, not {shops!r}")
    n = len(set(shops))
    return f"{', '.join(shops)}" + (" — DON'T RECOMMEND" if n >= RETAILER_WARNINGS else " — one shop: only in cons")


def over_limit(i, limits):
    """Nutrients above the adult upper limit at the full label serving."""
    daily = i.get("label_daily") or {}
    unknown = set(daily) - set(limits)
    if unknown:
        sys.exit(f"{i['name']}: no upper limit for {', '.join(sorted(unknown))} in \"limits\"")
    return [f"{k} {v:g} at a limit of {limits[k]:g}" for k, v in daily.items() if v > limits[k] + EPS]


def has_prop65(i):
    return bool(i.get("prop65", i.get("prop65_shown", False)))


def new_product_flag(i, today):
    """Listed on iHerb for less than a year: buyers may not have found the problems yet."""
    fa = i.get("first_available")
    if not fa:
        return ""
    try:
        y, mth = (int(x) for x in fa.split("-")[:2])
    except ValueError:
        sys.exit(f"{i['name']}: first_available must be YYYY-MM, not {fa!r}")
    months = (today.year - y) * 12 + today.month - mth
    return f"on iHerb {months} mo., reviews: {i['reviews']}" if months < NEW_PRODUCT_MONTHS else ""


def few_reviews_flag(i, today):
    """Few reviews on a product that isn't new, or whose listing date is unknown. few_reviews_penalty
    lowers its score a little, but a quality certificate can still lift it to the top."""
    if i["reviews"] >= FEW_REVIEWS or new_product_flag(i, today):
        return ""
    fa = i.get("first_available")
    return f"reviews: {i['reviews']}, " + (f"on iHerb since {fa}" if fa else "listing date unknown")


def criteria(items, brands, year, price_key="_ppd"):
    # Price and review baselines use products without Prop 65 only, so products at the end
    # of the top don't change the others' scores and order.
    base = [i for i in items if not has_prop65(i)] or items
    # Regular prices: a sale on one product must not lower everyone else's Price score.
    pmin = min(i.get("_ppd_regular", i["_ppd"]) for i in base)
    reps = brand_representatives(base)
    c_mean = statistics.mean(i["rating"] for i in reps) if reps else RATING_FLOOR
    m = statistics.median(i["reviews"] for i in reps) if reps else 0
    out = []
    for i in items:
        b = brand_of(i)
        bdata = dict(brands.get(b, {}))
        if not brands and i.get("brand_prop65_other"):
            bdata["prop65_actions"] = True
        bscore, _, _ = brand_score(bdata, year)
        lv, _ = effective_level(i, year)
        quality = clip(LEVEL_SCORE[lv] + 5 * i.get("extra_confirmations", 0) - oxidation_penalty(i))
        comp = (40 if i.get("reference_raw") else 0) + (30 if i.get("clean_excipients") else 0) \
            + DOSE_FIT_SCORE[i["_fit"]]
        ppd = i.get(price_key, i["_ppd"])
        price = 100 * pmin / ppd
        v = i["reviews"]
        if v and i["rating"] is None:
            sys.exit(f"{i['name']}: {v} reviews but no rating")
        r_star = (v * i["rating"] + m * c_mean) / (v + m) if v else c_mean
        rev = clip((r_star - 4.0) * 100 - complaint_penalty(i)[0] - few_reviews_penalty(i))
        out.append({"name": i["name"], "brand": b, "quality": quality, "brand_score": bscore,
                    "composition": clip(comp), "price": clip(price), "reviews": rev, "r_star": r_star,
                    "prop65": has_prop65(i), "ppd": ppd, "fit": i["_fit"], "note": i["_note"],
                    "level": lv})
    return out


KEYMAP = {"quality": "quality", "brand": "brand_score", "composition": "composition",
          "price": "price", "reviews": "reviews"}


def total(row, w):
    return sum(row[KEYMAP[k]] * w[k] for k in w) / 100


def rank(rows, w):
    """Places by brand: all products without Prop 65 first, then with Prop 65 (by score within).
    A brand's place is set by its first version in this order; other versions share its row."""
    ordered = sorted(rows, key=lambda r: (not r["prop65"], total(r, w), r["quality"], r["brand_score"]),
                     reverse=True)
    places, index = [], {}
    for r in ordered:
        b = r["brand"]
        if b in index:
            places[index[b]]["others"].append(r)
        else:
            index[b] = len(places)
            places.append({"best": r, "others": []})
    return places


def dedupe(items, brands, year):
    """One product — one row. Products of one brand with the same "product" value differ only in
    package, gelatin, coating or flavor: keep the one without Prop 65, then the largest package,
    then the best score. Returns (kept, [(dropped, kept instead)])."""
    groups = {}
    for i in items:
        if i.get("product"):
            groups.setdefault((brand_of(i), i["product"]), []).append(i)
    if not any(len(g) > 1 for g in groups.values()):
        return items, []
    w, _ = weights_for(items, year)
    tot = {id(i): total(r, w) for i, r in zip(items, criteria(items, brands, year))}
    drop = {}
    for g in groups.values():
        best = max(g, key=lambda i: (not has_prop65(i), float(i.get("units", 0)), tot[id(i)]))
        drop.update({id(i): (i, best) for i in g if i is not best})
    return [i for i in items if id(i) not in drop], list(drop.values())


def weights_for(items, year):
    # Like the price and review baselines, the weights decision uses products without Prop 65:
    # otherwise a lone A product at the end of the top would change the weights for everyone.
    base = [i for i in items if not has_prop65(i)] or items
    # A current certificate (B without test_year) is ongoing control, so it counts like level A here:
    # with low quality weight the cheapest untested product beat the only certified one (calcium +
    # magnesium, December 2026). A one-lot report ordered by the seller isn't enough.
    def proven(i):
        lv = effective_level(i, year)[0]
        return lv == "A" or (lv == "B" and not i.get("test_year"))
    no_proof = not any(proven(i) for i in base)
    return (NO_PROOF_WEIGHTS if no_proof else BASE_WEIGHTS), no_proof


def near_ties(ranked, w):
    out = []
    for k in TIE_BOUNDARIES:
        if len(ranked) > k:
            a, b = ranked[k - 1]["best"], ranked[k]["best"]
            if a["prop65"] == b["prop65"] and total(a, w) - total(b, w) < TIE_GAP:
                out.append((k, a["brand"], b["brand"], total(a, w), total(b, w)))
    return out


# ---------- modes ----------

def shortlist(rows, w, n):
    rest = {k: v for k, v in w.items() if k != "brand"}
    s = sum(rest.values())
    w0 = {k: v * 100 / s for k, v in rest.items()}
    w0["brand"] = 0
    ranked = rank(rows, w0)
    print("Finalists without the Brand criterion (weights "
          + ", ".join(f"{NAMES[k]} {v:.0f}" for k, v in w0.items() if v) + "):")
    for i, p in enumerate(ranked, 1):
        mark = "" if i <= n else "   (outside the list)"
        print(f"  {i:>2}. {p['best']['brand']} — {p['best']['name']} — {total(p['best'], w0):.1f}{mark}")
    print(f"\nCollect brand data for the first {n} (from the brand database first), then run without --shortlist.")


def compare(rows, w, a, b):
    ranked = rank(rows, w)
    best = {p["best"]["brand"].lower(): (n, p["best"]) for n, p in enumerate(ranked, 1)}
    pa, pb = best.get(a.lower()), best.get(b.lower())
    if not pa or not pb:
        sys.exit(f"No brand: {a if not pa else b}. Available: {', '.join(p['best']['brand'] for p in ranked)}")
    (na, ra), (nb, rb) = pa, pb
    print(f"#{na} {ra['brand']} ({ra['name']}) — {total(ra, w):.2f}")
    print(f"#{nb} {rb['brand']} ({rb['name']}) — {total(rb, w):.2f}")
    print(f"\n{'Criterion':12} | {'A':>5} | {'B':>5} | wt  | contribution to A − B")
    for k in w:
        x, y = ra[KEYMAP[k]], rb[KEYMAP[k]]
        print(f"{NAMES[k]:12} | {x:5.1f} | {y:5.1f} | {w[k]:3} | {(x - y) * w[k] / 100:+6.2f}")
    print(f"{'Total':12} |       |       |     | {total(ra, w) - total(rb, w):+6.2f}")
    print(f"\nPrice per dose: A {CUR}{ra['ppd']:.3f} ({ra['fit']}, {ra['note']}); "
          f"B {CUR}{rb['ppd']:.3f} ({rb['fit']}, {rb['note']})")


def sale_check(items, brands, year, w, ranked):
    """How the top 10 changes if products on sale are priced at their regular price."""
    sale = [i for i in items if "_ppd_regular" in i]
    if not sale:
        return
    rows_reg = criteria(items, brands, year, price_key="_ppd_regular")
    ranked_reg = rank(rows_reg, w)
    top = [p["best"]["brand"] for p in ranked[:10]]
    top_reg = [p["best"]["brand"] for p in ranked_reg[:10]]
    print("\nSales (sale price vs regular):")
    for i in sale:
        b = brand_of(i)
        place = top.index(b) + 1 if b in top else None
        place_reg = top_reg.index(b) + 1 if b in top_reg else None
        status = ("stays in the top without the sale" if place and place_reg else
                  "IN THE TOP ONLY THANKS TO THE SALE — say so in the output" if place else "outside the top either way")
        print(f"  {i['name']}: −{i['_sale']:.0%}; place {place or '—'} → {place_reg or '—'} at regular price; {status}")
    if top[0] != top_reg[0]:
        print(f"  Leader at regular prices — {top_reg[0]} (now {top[0]}) — say so in the output.")


def complaints_report(items, ranked):
    """Complaints of finalists: 1–3★ share vs the category, confirmed themes, penalty, flags."""
    by_name = {i["name"]: i for i in items}
    top = [p["best"]["name"] for p in ranked[:12]]
    shares = [low_share(i) for i in items if low_share(i) is not None]
    med = statistics.median(shares) if len(shares) >= 3 else None
    lines, missing = [], []
    for n, name in enumerate(top, 1):
        i = by_name[name]
        sh = low_share(i)
        if "complaint_themes" not in i and "complaints_penalty" not in i:
            missing.append(i.get("brand", name))
        pen, flags = complaint_penalty(i)
        themes = i.get("complaint_themes") or {}
        parts = [f"#{n} {name[:40]}"]
        if sh is not None:
            high = sh >= LOW_SHARE_MIN and (med is None or sh >= LOW_SHARE_FLAG * med)
            parts.append(f"1–3★ {sh:.1%}" + (" HIGH — say so in the output" if high else ""))
        if themes:
            parts.append("themes " + ", ".join(f"{t} {c}" for t, c in sorted(themes.items(), key=lambda x: -x[1])))
        if i.get("low_reviews_read") is not None:
            parts.append(f"read {i['low_reviews_read']}")
        if pen:
            parts.append(f"penalty −{pen:g}")
        parts += flags
        if len(parts) > 1:
            lines.append("  " + " | ".join(parts))
    if lines or missing:
        print("\nComplaints (top 12" + (f"; median 1–3★ share {med:.1%}" if med is not None else "") + "):")
        for l in lines:
            print(l)
        if missing:
            print("  Reviews not read yet: " + ", ".join(missing) + " — read them or mark 'reviews not read'.")


def print_table(ranked, w, no_proof):
    """The top itself."""
    print("Weights:", w, "(no level A or current certificate — weights redistributed)" if no_proof else "")
    print(f"{'#':>2} | {'Product':38} | Qua | Brand | Comp | Pric | Rev (R*) | Tot  | {CUR.strip()}/dose")

    def line(prefix, r):
        name = ("⚠P65 " if r["prop65"] else "") + r["name"]
        print(f"{prefix:>2} | {name[:38]:38} | {r['quality']:3.0f} | {r['brand_score']:5.0f} | "
              f"{r['composition']:4.0f} | {r['price']:4.0f} | {r['reviews']:3.0f} ({r['r_star']:.2f}) | "
              f"{total(r, w):5.1f} | {CUR}{r['ppd']:.3f} {r['fit']}, {r['note']}")

    for n, p in enumerate(ranked, 1):
        line(n, p["best"])
        for o in p["others"]:
            line("↳", o)


def price_date_report(top12, today):
    """Prices of the top 12 without a date or from an old page copy."""
    dated = [(i["name"], price_date_flag(i, today)) for i in top12]
    if any(f for _, f in dated):
        print("\nPrice dates (top 12) — confirm on the live page of another package size (iherb-access.md):")
        for name, f in dated:
            if f:
                print(f"  {name}: {f}")


def oxidation_report(items):
    """Oils with a high TOTOX."""
    oxidized = [i for i in items if oxidation_penalty(i)]
    if oxidized:
        print(f"\nHigh oxidation (TOTOX > {TOTOX_HIGH}, Quality −{TOTOX_PENALTY}) — say so in cons: "
              + ", ".join(f"{i['name']} ({i['totox']:g})" for i in oxidized))


def retailer_report(top12):
    """Prop 65 in other shops: warnings, and what of the first 5 wasn't searched."""
    warned = [(n, i["name"], retailer_flag(i)) for n, i in enumerate(top12, 1) if retailer_flag(i)]
    if warned:
        print("\nProp 65 warnings in other shops — say so in the Prop 65 line and in cons:")
        for n, name, f in warned:
            print(f"  #{n} {name}: {f}")
    not_searched = [i["name"] for i in top12[:5] if "prop65_retailers" not in i]
    if not_searched:
        print("\nOther shops not checked for Prop 65 (top 5; also check every product you recommend): " + "; ".join(not_searched))


def limit_report(top12, limits):
    """Label servings above the adult upper limit."""
    over = [(i["name"], over_limit(i, limits)) for i in top12]
    if any(o for _, o in over):
        print("\nLabel serving above the upper limit — say so in cons and give a safe number of units:")
        for name, o in over:
            if o:
                print(f"  {name}: {', '.join(o)}")


def robustness_report(rows, ranked, w):
    """Does the leader or the top 3 change with the weights?"""
    base_top3 = [p["best"]["brand"] for p in ranked[:3]]
    print("\nRobustness (weight ±10, taken from price):")
    stable = True
    for crit in ("quality", "brand"):
        for d in (-10, 10):
            if w[crit] + d < 0 or w["price"] - d < 0:
                continue
            w2 = dict(w, **{crit: w[crit] + d, "price": w["price"] - d})
            top3 = [p["best"]["brand"] for p in rank(rows, w2)[:3]]
            changed = top3[0] != base_top3[0] or set(top3) != set(base_top3)
            stable &= not changed
            print(f"  {NAMES[crit].lower()} {w2[crit]}, price {w2['price']}: leader {top3[0]}; "
                  f"top 3 {'changes: ' + ', '.join(top3) if changed else 'same'}")
    print("Result: ranking is robust" if stable else "Result: leader/top 3 depend on weights — say so in the output")


def tie_report(ranked, w):
    """Near ties at the boundaries of the top."""
    for k, a, b, ta, tb in near_ties(ranked, w):
        print(f"Near tie at the {k}/{k + 1} boundary: {a} {ta:.2f} and {b} {tb:.2f} — say so in the output.")


def test_age_report(items, year):
    """Stale and expired one-off tests."""
    tests = [(i["name"], effective_level(i, year)[1]) for i in items if effective_level(i, year)[1]]
    if tests:
        print("\nTest age:")
        for name, msg in tests:
            print(f"  {name}: {msg}")


def brand_check_report(ranked, brands, today):
    """Unchecked penalties and stale brand records among the top 12."""
    top12 = [p["best"]["brand"] for p in ranked[:12]]
    todo = [(b, unchecked_penalties(brands.get(b, {}))) for b in top12]
    todo = [(b, u) for b, u in todo if u]
    if todo and brands:
        print("\nUNCHECKED penalties for top-12 brands (null = no penalty) — check and rescore:")
        for b, u in todo:
            print(f"  {b}: {', '.join(u)}")
    stale = [(b, stale_check(brands.get(b, {}), today)) for b in top12 if b in brands]
    old = [(b, d) for b, d in stale if d is not None and d > BRAND_CHECK_DAYS]
    nodate = [b for b, d in stale if d is None]
    if old:
        print(f"\nBrand check older than {BRAND_CHECK_DAYS} days — recheck: "
              + ", ".join(f"{b} ({d} days)" for b, d in old))
    if nodate:
        print("No check date (checked): " + ", ".join(nodate))


def brand_report(items, brands, ranked, year):
    """Brand scores with flags; a doubtful leader; weak brands in the top 10."""
    print("\nBrands:")
    for b in sorted({brand_of(i) for i in items}):
        s, age, flags = brand_score(brands.get(b, {}), year)
        print(f"  {b}: {s:.0f}" + (f", {age} years" if age is not None else "") +
              (f" — {'; '.join(flags)}" if flags else ""))
    leader = ranked[0]["best"]["brand"]
    _, _, lflags = brand_score(brands.get(leader, {}), year)
    lflags = [f for f in lflags if not f.startswith("penalties")]
    if lflags:
        print(f"Leader {leader}: {'; '.join(lflags)} — say so in the output.")

    weak = [(n, p["best"]["brand"], p["best"]["brand_score"]) for n, p in enumerate(ranked[:10], 1)
            if p["best"]["brand_score"] <= WEAK_BRAND + EPS]
    if weak and brands:
        print(f"\nWeak brands in the top 10 (Brand ≤ {WEAK_BRAND}) — say so in cons, don't recommend: "
              + "; ".join(f"#{n} {b} ({s:.0f})" for n, b, s in weak))


def new_product_report(items, ranked, today):
    """Products with a short history or few reviews in the top 10."""
    for title, flag in (("New products", new_product_flag), ("Few reviews", few_reviews_flag)):
        f = {i["name"]: flag(i, today) for i in items}
        found = [(n, p["best"]["brand"], f[p["best"]["name"]]) for n, p in enumerate(ranked[:10], 1)
                 if f[p["best"]["name"]]]
        for where, part in (("in the top 3 — say so in the output", [x for x in found if x[0] <= 3]),
                            ("in places 4–10", [x for x in found if x[0] > 3])):
            if part:
                print(f"\n{title} {where}: " + "; ".join(f"#{n} {b} ({t})" for n, b, t in part))


def composition_report(items):
    """Raw material and excipients that are the same for everyone don't tell the products apart."""
    if len({brand_of(i) for i in items}) > 1 and len({(bool(i.get("reference_raw")), bool(i.get("clean_excipients")))
                                                      for i in items}) == 1:
        print("\nComposition doesn't separate the products: raw material and excipients score the same for all, "
              "only dose fit differs. Say so in the output.")


def small_top_report(ranked):
    if len(ranked) < SMALL_TOP:
        print(f"\nSmall top: brands passed: {len(ranked)}. Medians and \"top 3\" mean little here — "
              "short output, don't pad the list.")


def level_report(rows):
    """Is there enough verified data to tell the products apart?"""
    lv = {}
    for r in rows:
        if r["brand"] not in lv or LEVEL_ORDER.index(r["level"]) < LEVEL_ORDER.index(lv[r["brand"]]):
            lv[r["brand"]] = r["level"]
    d_share = sum(1 for x in lv.values() if x == "D") / len(lv)
    if d_share >= 0.6:
        better = [b for b, x in lv.items() if x != "D"]
        print(f"\nQuality barely distinguishable: level D for {d_share:.0%} of brands — brand and price decide the order. "
              f"Say so in the output. Better product data: {', '.join(better) if better else 'nobody'}.")


def parse_args(argv):
    opts = {"year": None, "shortlist": None, "compare": None}
    pos, k = [], 0
    while k < len(argv):
        a = argv[k]
        if a == "--year":
            opts["year"] = int(argv[k + 1]); k += 2
        elif a == "--shortlist":
            try:
                opts["shortlist"] = int(argv[k + 1])
            except (IndexError, ValueError):
                sys.exit("--shortlist needs a number, e.g. --shortlist 15")
            k += 2
        elif a == "--compare":
            if k + 2 >= len(argv):
                sys.exit('--compare needs two brands: --compare "Thorne" "Nutricost"')
            opts["compare"] = (argv[k + 1], argv[k + 2]); k += 3
        else:
            pos.append(a); k += 1
    if not pos:
        sys.exit(__doc__)
    if len(pos) > 1 and opts["year"] is None:
        opts["year"] = int(pos[1])
    return pos[0], opts


def set_currency(data):
    """One currency per file: prices of different iHerb regions aren't comparable."""
    global CUR
    cur = data.get("currency", "USD") if isinstance(data, dict) else "USD"
    items = data["items"] if isinstance(data, dict) else data
    other = sorted({i["currency"] for i in items if i.get("currency")} - {cur})
    if other:
        sys.exit(f"Mixed currencies: the file is in {cur}, products in {', '.join(other)}. "
                 "Take all prices from one iHerb region; don't convert.")
    CUR = "$" if cur == "USD" else cur + " "


def main():
    path, opts = parse_args(sys.argv[1:])
    data = json.load(open(path, encoding="utf-8"))
    set_currency(data)
    today = datetime.date.today()
    if isinstance(data, dict) and data.get("date"):
        today = datetime.date.fromisoformat(data["date"])
    year = opts["year"] or today.year

    if isinstance(data, list):
        items, brands = data, {}
    else:
        items, brands = data["items"], data.get("brands", {})
    items, floored = rating_floor(items)
    if floored:
        print("Excluded by the rating floor (< 4.0 with 100+ reviews) — list them in exclusions: "
              + "; ".join(f"{i['name']} ({i['rating']}, {i['reviews']} reviews)" for i in floored) + "\n")
    if not items:
        sys.exit("No products left after the rating floor.")
    prepare(items)
    items, dropped = dedupe(items, brands, year)
    if dropped:
        print("Same product, another package or version — not in the top (mention a cheaper one in pros/cons):")
        for i, best in dropped:
            print(f"  {i['name']} ({CUR}{i['_ppd']:.3f}) → {best['name']} ({CUR}{best['_ppd']:.3f})"
                  + (" — CHEAPER per dose" if i["_ppd"] < best["_ppd"] - EPS else ""))
        print()

    if opts["shortlist"] is not None:
        w, _ = weights_for(items, year)
        shortlist(criteria(items, {}, year), w, opts["shortlist"])
        return

    if isinstance(data, list):
        print("WARNING: no brands section — Brand = 0 for everyone. Collect brand data.\n")
    else:
        missing = sorted({brand_of(i) for i in items} - set(brands))
        if missing:
            print(f"WARNING: no brand data for {', '.join(missing)} — their Brand = 0.\n")

    rows = criteria(items, brands, year)
    w, no_proof = weights_for(items, year)

    if opts["compare"]:
        compare(rows, w, *opts["compare"])
        return

    ranked = rank(rows, w)
    by_name = {i["name"]: i for i in items}
    top12 = [by_name[p["best"]["name"]] for p in ranked[:12]]
    limits = data.get("limits", {}) if isinstance(data, dict) else {}

    print_table(ranked, w, no_proof)
    price_date_report(top12, today)
    oxidation_report(items)
    retailer_report(top12)
    limit_report(top12, limits)
    robustness_report(rows, ranked, w)
    tie_report(ranked, w)
    sale_check(items, brands, year, w, ranked)
    test_age_report(items, year)
    brand_check_report(ranked, brands, today)
    brand_report(items, brands, ranked, year)
    new_product_report(items, ranked, today)
    complaints_report(items, ranked)
    level_report(rows)
    composition_report(items)
    small_top_report(ranked)


if __name__ == "__main__":
    if hasattr(signal, "SIGPIPE"):  # "score.py data.json | head" must not end in a traceback
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    main()
