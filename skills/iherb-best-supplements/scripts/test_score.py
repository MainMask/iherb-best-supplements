#!/usr/bin/env python3
"""Tests for score.py and notion_brands.py. Run: python3 scripts/test_score.py (from the skill folder)."""
import datetime
import json
import os
import signal
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score  # noqa: E402

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixtures")
SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py")


def item(name, brand, level, price, units, reviews=1000, rating=4.8, prop65=False, **kw):
    d = {"name": name, "brand": brand, "level": level, "reference_raw": False, "clean_excipients": True,
         "price": price, "units": units, "dose": 5, "form": "powder", "rating": rating,
         "reviews": reviews, "prop65": prop65}
    d.update(kw)
    return d


class WeightsTest(unittest.TestCase):
    def test_a_only_in_prop65_does_not_keep_base_weights(self):
        items = score.prepare([item("A", "A", "A", 30, 300, prop65=True, test_year=2026),
                               item("B", "B", "C", 40, 450)])
        w, no_proof = score.weights_for(items, 2026)
        self.assertTrue(no_proof)
        self.assertEqual(w, score.NO_PROOF_WEIGHTS)

    def test_a_without_prop65_keeps_base_weights(self):
        items = score.prepare([item("A", "A", "A", 30, 300, test_year=2026), item("B", "B", "B", 40, 450)])
        w, no_proof = score.weights_for(items, 2026)
        self.assertFalse(no_proof)
        self.assertEqual(w, score.BASE_WEIGHTS)


    def test_current_certificate_keeps_base_weights_one_lot_report_does_not(self):
        for extra, expected in (({}, score.BASE_WEIGHTS), ({"test_year": 2025}, score.NO_PROOF_WEIGHTS)):
            items = score.prepare([item("B", "B", "B", 40, 450, **extra), item("D", "D", "D", 10, 450)])
            self.assertEqual(score.weights_for(items, 2026)[0], expected)


class NoReviewsTest(unittest.TestCase):
    def test_no_rating_scores_and_does_not_shift_the_mean(self):
        base = [item("A", "A", "C", 40, 450, rating=4.6), item("B", "B", "C", 40, 450, rating=4.8)]
        r1 = score.criteria(score.prepare([dict(i) for i in base]), {}, 2026)
        r2 = score.criteria(score.prepare([dict(i) for i in base] + [item("N", "N", "C", 40, 450, reviews=0, rating=None)]), {}, 2026)
        self.assertEqual([r["reviews"] for r in r1], [r["reviews"] for r in r2[:2]])
        self.assertAlmostEqual(r2[2]["reviews"], 40)  # category mean 4.7 minus 30


class WarningsTest(unittest.TestCase):
    def test_retailer_warnings(self):
        f = lambda s: score.retailer_flag(item("X", "X", "D", 1, 1, prop65_retailers=s))
        self.assertIsNone(f([]))
        self.assertIn("only in cons", f(["Amazon"]))
        self.assertIn("DON'T RECOMMEND", f(["Amazon", "VitaminLife"]))

    def test_upper_limit(self):
        it = lambda mg: item("X", "X", "D", 1, 1, label_daily={"magnesium": mg})
        self.assertEqual(score.over_limit(it(350), {"magnesium": 350}), [])
        self.assertEqual(len(score.over_limit(it(500), {"magnesium": 350})), 1)
        with self.assertRaises(SystemExit):
            score.over_limit(it(500), {})


class CalciumMagnesiumRegressionTest(unittest.TestCase):
    """Frozen calcium + magnesium run of 2026-12-26: one certified product, the rest are level D."""
    PATH = os.path.join(FIXTURES, "calcium-magnesium-2026-12.json")

    def test_certified_product_leads_and_the_cheapest_is_flagged(self):
        with open(self.PATH, encoding="utf-8") as f:
            data = json.load(f)
        items = score.prepare(data["items"])
        w, _ = score.weights_for(items, 2026)
        order = [p["best"]["brand"] for p in score.rank(score.criteria(items, data["brands"], 2026), w)]
        self.assertEqual(order[:4], ["Thorne", "NOW Foods", "Solgar", "Swanson"])
        self.assertEqual(order[-1], "Carlson")  # Prop 65
        out = subprocess.run([sys.executable, SCRIPT, self.PATH], capture_output=True, text=True, check=True).stdout
        self.assertIn("Herbsdaily — DON'T RECOMMEND", out)
        self.assertIn("Amazon — one shop", out)
        self.assertIn("magnesium 500 at a limit of 350", out)


class GuaranaRegressionTest(unittest.TestCase):
    """Frozen guarana run of 2026-12-27: three products, all level D."""
    PATH = os.path.join(FIXTURES, "guarana-2026-12.json")

    def order(self, **sn):
        with open(self.PATH, encoding="utf-8") as f:
            data = json.load(f)
        data["brands"]["Source Naturals"].update(sn)
        items = score.prepare(data["items"])
        w, _ = score.weights_for(items, 2026)
        return [p["best"]["brand"] for p in score.rank(score.criteria(items, data["brands"], 2026), w)]

    def test_a_missed_fda_letter_changes_the_leader(self):
        self.assertEqual(self.order(), ["Nutricost", "Source Naturals", "KAL"])
        self.assertEqual(self.order(serious_fda="none")[0], "Source Naturals")

    def test_flags(self):
        def run(path):
            return subprocess.run([sys.executable, SCRIPT, path], capture_output=True, text=True, check=True).stdout
        out = run(self.PATH)
        self.assertIn("Few reviews in the top 3", out)
        self.assertNotIn("New products", out)
        self.assertIn("Composition doesn't separate", out)
        self.assertIn("Small top: brands passed: 3", out)
        big = run(os.path.join(FIXTURES, "calcium-magnesium-2026-12.json"))
        self.assertNotIn("Small top", big)
        self.assertNotIn("Composition doesn't separate", big)


class NewProductTest(unittest.TestCase):
    today = datetime.date(2026, 12, 12)

    def test_few_reviews(self):
        old = item("X", "X", "B", 1, 1, reviews=46, first_available="2010-08")
        self.assertEqual(score.new_product_flag(old, self.today), "")
        self.assertIn("since 2010-08", score.few_reviews_flag(old, self.today))
        self.assertIn("unknown", score.few_reviews_flag(item("X", "X", "B", 1, 1, reviews=21), self.today))
        self.assertEqual(score.few_reviews_flag(item("X", "X", "B", 1, 1, reviews=50), self.today), "")

    def test_recent_listing(self):
        f = score.new_product_flag(item("X", "X", "B", 1, 1, first_available="2026-07"), self.today)
        self.assertIn("5 mo.", f)
        both = item("X", "X", "B", 1, 1, reviews=5, first_available="2026-07")
        self.assertEqual(score.few_reviews_flag(both, self.today), "")  # one flag is enough

    def test_established(self):
        self.assertEqual(score.new_product_flag(item("X", "X", "B", 1, 1, first_available="2016-09"),
                                                self.today), "")


class PriceTest(unittest.TestCase):
    def test_powder_price_per_dose(self):
        it = score.prepare([item("X", "X", "C", 38.46, 1000)])[0]
        self.assertAlmostEqual(it["_ppd"], 0.1923, places=4)
        self.assertEqual(it["_fit"], "exact")


class CliTest(unittest.TestCase):
    def test_full_run_reports_new_products_in_top3(self):
        data = {"date": "2026-12-12", "items": [
            item("New", "New", "B", 43, 450, reviews=21, first_available="2026-04"),
            item("Old", "Old", "B", 44, 450, reviews=7000, first_available="2016-09"),
            item("Cheap", "Cheap", "C", 38, 1000, reviews=5000),
            item("P65", "P65", "A", 30, 300, prop65=True, test_year=2026)],
            "brands": {}}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        try:
            out = subprocess.run([sys.executable, SCRIPT, f.name], capture_output=True, text=True,
                                 check=True).stdout
        finally:
            os.unlink(f.name)
        self.assertNotIn("no level A", out)  # New and Old have a current certificate
        self.assertIn("New products in the top 3", out)
        self.assertIn("New (on iHerb 8 mo., reviews: 21", out)


class NotionBrandsTest(unittest.TestCase):
    def test_row_conversion(self):
        import notion_brands as nb
        b = nb.row_to_brand({"Brand": "Thorne", "date:Checked:start": "2026-12-12", "Founded": 1984.0,
                             "Line certificates": "nsf_usp", "GMP in registry": "__YES__",
                             "Manufacturer disclosed": "__YES__", "Public COAs": "__NO__", "FDA": "none",
                             "Failed test": "not checked", "Prop 65 in 5 years": "yes"})
        self.assertEqual(b["founded"], 1984)
        self.assertTrue(b["gmp_third_party"])
        self.assertFalse(b["public_coa"])
        self.assertIsNone(b["failed_independent_test"])
        self.assertTrue(b["prop65_actions"])
        score_value, _, flags = score.brand_score(b, 2026)
        self.assertEqual(score_value, 60)  # 20 age + 30 NSF + 15 GMP + 10 manufacturer − 15 Prop 65
        self.assertTrue(any("penalties unchecked" in f for f in flags))

    def test_unknown_fda_is_unchecked(self):
        import notion_brands as nb
        self.assertIsNone(nb.row_to_brand({"FDA": "not checked"})["serious_fda"])


class BrandMapTest(unittest.TestCase):
    """A brand database whose property names and values are in another language."""
    MAP = {"fields": {"brand": "Marke", "checked": "date:Datum:start", "founded": "Jahr", "independent_cert": "Zertifikate",
                      "gmp_third_party": "GMP-Register", "manufacturer_disclosed": "Hersteller",
                      "public_coa": "Analysen", "failed_independent_test": "Test", "prop65_actions": "P65"},
           "values": {"ja": "yes", "nein": "no", "offen": "not checked"}}
    ROW = {"Marke": "X", "date:Datum:start": "2026-12-12", "Jahr": 1990, "Zertifikate": "nsf_usp",
           "GMP-Register": "__YES__", "Hersteller": "__NO__", "Analysen": "__NO__", "FDA": "offen",
           "Test": "nein", "P65": "ja"}

    def test_map(self):
        import notion_brands as nb
        b = nb.rows_to_brands([self.ROW], self.MAP)["X"]
        self.assertEqual((b["founded"], b["serious_fda"], b["failed_independent_test"], b["prop65_actions"]),
                         (1990, None, False, True))

    def test_without_a_map_it_stops(self):
        import notion_brands as nb
        for mapping in (None, {"fields": self.MAP["fields"]}, {"fields": {"typo": "X"}}):
            with self.assertRaises(SystemExit):
                nb.rows_to_brands([self.ROW], mapping)


class UnknownSelectValueTest(unittest.TestCase):
    def test_unknown_value_stops_in_every_select(self):
        import notion_brands as nb
        for prop in ("FDA", "Line certificates", "Failed test", "Prop 65 in 5 years"):
            with self.assertRaises(SystemExit, msg=prop):
                nb.row_to_brand({"Brand": "X", prop: "something else"})
        self.assertEqual(nb.row_to_brand({"Brand": "X"})["independent_cert"], "none")


class EnglishOnlyTest(unittest.TestCase):
    def test_no_cyrillic_in_the_repository(self):
        skill = os.path.dirname(os.path.dirname(SCRIPT))
        repo = os.path.dirname(os.path.dirname(skill))
        root = repo if os.path.exists(os.path.join(repo, "CHANGELOG.md")) else skill
        bad = []
        for folder, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
            for f in files:
                with open(os.path.join(folder, f), encoding="utf-8", errors="ignore") as fh:
                    bad += [f"{f}:{n}" for n, line in enumerate(fh, 1) if any("\u0400" <= c <= "\u04ff" for c in line)]
        self.assertEqual(bad, [])


class VersionTest(unittest.TestCase):
    def test_skill_version_matches_the_changelog(self):
        import re
        skill = os.path.dirname(os.path.dirname(SCRIPT))
        log = os.path.join(os.path.dirname(os.path.dirname(skill)), "CHANGELOG.md")
        with open(os.path.join(skill, "SKILL.md"), encoding="utf-8") as f:
            version = re.search(r"^Version: (\d+\.\d+\.\d+)$", f.read(), re.M)
        self.assertIsNotNone(version, "SKILL.md has no Version line")
        if os.path.exists(log):  # an installed copy has no changelog
            with open(log, encoding="utf-8") as f:
                self.assertEqual(version[1], re.search(r"^## (\d+\.\d+\.\d+)", f.read(), re.M)[1])


class FilesTest(unittest.TestCase):
    """SKILL.md is split into parts: every file it or a reference names must exist and be named somewhere."""
    def test_named_files_exist_and_none_is_orphaned(self):
        import re
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        refs = sorted(f for f in os.listdir(os.path.join(root, "references")) if f.endswith(".md"))
        with open(os.path.join(root, "SKILL.md"), encoding="utf-8") as f:
            skill = f.read()
        for f in refs:
            self.assertTrue(f"references/{f}" in skill, f"{f} is not named in SKILL.md")
        texts = [skill] + [open(os.path.join(root, "references", f), encoding="utf-8").read() for f in refs]
        for name in set(re.findall(r"`references/([\w-]+\.md)`", "".join(texts))):
            self.assertIn(name, refs)


class DoseFitTest(unittest.TestCase):
    """Dose fit: cases from the L-theanine run (Doctor's Best 150 mg) and SKILL.md rules."""

    def fit(self, unit_amount, form="capsule", dose=200):
        it = score.prepare([item("X", "X", "C", 20, 60, form=form, unit_amount=unit_amount, dose=dose)])[0]
        return it["_fit"], round(it["_ppd"], 4)

    def test_150_mg_at_200_is_over_two_units(self):
        self.assertEqual(self.fit(150), ("over", round(2 * 20 / 60, 4)))

    def test_two_units_make_exact(self):
        self.assertEqual(self.fit(100)[0], "exact")

    def test_scored_tablet_splits(self):
        self.assertEqual(self.fit(400, form="tablet"), ("split", round(20 / 60 / 2, 4)))

    def test_capsule_cannot_split(self):
        self.assertEqual(self.fit(400)[0], "over")


class UnitsPerDoseTest(unittest.TestCase):
    """Convenience: one or two units per dose keep the full score, more lose it. Powder isn't affected."""

    def one(self, **kw):
        return score.prepare([item("X", "X", "C", 30, 100, **kw)])[0]

    def test_two_units_keep_full_score_three_and_four_lose_it(self):
        fits = [self.one(form="capsule", unit_amount=u, dose=600)["_fit"] for u in (600, 300, 200, 150)]
        self.assertEqual(fits, ["exact", "exact", "few", "many"])

    def test_powder_has_no_units(self):
        self.assertEqual(self.one()["_fit"], "exact")

    def test_by_amount_is_not_rounded_to_whole_units(self):
        # Viva Naturals: 1.035 g per softgel at $ per 1 g used to be "over" and lost 4.5 points
        i = self.one(form="by_amount", unit_amount=1.035, dose=1)
        self.assertEqual(i["_fit"], "exact")
        self.assertAlmostEqual(i["_ppd"], 30 / 103.5)

    def test_by_amount_units(self):
        fits = [self.one(form="by_amount", unit_amount=u, dose=1)["_fit"] for u in (0.75, 0.5, 0.375, 0.3)]
        self.assertEqual(fits, ["exact", "exact", "few", "many"])

    def test_unknown_form_is_an_error(self):
        with self.assertRaises(SystemExit):
            self.one(form="softgel", unit_amount=1, dose=1)


class ActiveSubstanceTest(unittest.TestCase):
    """Price is compared by the active substance, not by the package."""

    def test_same_price_forty_percent_less_substance_loses(self):
        items = score.prepare([
            item("Weak", "Weak", "D", 30, 100, form="by_amount", unit_amount=0.6, dose=1),
            item("Full", "Full", "D", 30, 100, form="by_amount", unit_amount=1.0, dose=1)])
        rows = score.criteria(items, {}, 2026)
        w, _ = score.weights_for(items, 2026)
        self.assertEqual([p["best"]["brand"] for p in score.rank(rows, w)], ["Full", "Weak"])
        self.assertEqual([round(r["price"]) for r in rows], [60, 100])

    def test_unknown_amount_is_an_error(self):
        for form in ("capsule", "by_amount"):
            with self.assertRaises(SystemExit):
                score.prepare([item("X", "X", "D", 30, 100, form=form, unit_amount=None, dose=1)])


class CurrencyTest(unittest.TestCase):
    def tearDown(self):
        score.set_currency([])

    def test_label(self):
        for data, label in (({"items": []}, "$"), ({"currency": "AMD", "items": []}, "AMD ")):
            score.set_currency(data)
            self.assertEqual(score.CUR, label)

    def test_mixed_currencies_are_an_error(self):
        with self.assertRaises(SystemExit):
            score.set_currency({"currency": "USD", "items": [{"name": "X", "currency": "RUB"}]})


class DedupeTest(unittest.TestCase):
    """One product — one row, the largest package."""

    def names(self, *items):
        kept, dropped = score.dedupe(score.prepare(list(items)), {}, 2026)
        return [i["name"] for i in kept], [i["name"] for i, _ in dropped]

    def test_largest_package_wins_even_if_dearer_per_dose(self):
        self.assertEqual(self.names(item("90", "N", "D", 10, 90, product="U"),
                                    item("180", "N", "D", 30, 180, product="U")), (["180"], ["90"]))

    def test_same_size_best_score_wins(self):
        self.assertEqual(self.names(item("fish gelatin", "N", "D", 36, 180, product="U"),
                                    item("bovine", "N", "D", 29, 180, product="U"))[0], ["bovine"])

    def test_package_without_prop65_wins(self):
        self.assertEqual(self.names(item("1 kg", "N", "D", 30, 1000, product="U", prop65=True),
                                    item("300 g", "N", "D", 15, 300, product="U"))[0], ["300 g"])

    def test_different_products_and_brands_stay(self):
        kept, dropped = self.names(item("a", "N", "D", 1, 1, product="U"), item("b", "N", "D", 1, 2, product="V"),
                                   item("c", "M", "D", 1, 3, product="U"), item("d", "N", "D", 1, 4))
        self.assertEqual((len(kept), dropped), (4, []))


class Prop65OrderTest(unittest.TestCase):
    def test_prop65_goes_last_despite_higher_score(self):
        items = score.prepare([item("Best", "Best", "A", 20, 1000, prop65=True, test_year=2026,
                                    reference_raw=True),
                               item("Weak", "Weak", "D", 60, 300)])
        rows = score.criteria(items, {}, 2026)
        w, _ = score.weights_for(items, 2026)
        places = score.rank(rows, w)
        self.assertGreater(score.total(places[1]["best"], w), score.total(places[0]["best"], w))
        self.assertEqual([p["best"]["brand"] for p in places], ["Weak", "Best"])


def brand_to_row(name, b):
    """Reverse conversion — how a brand is stored in Notion (query_data_sources format)."""
    import notion_brands as nb
    tri = {True: "yes", False: "no", None: "not checked"}
    yes = lambda v: "__YES__" if v else "__NO__"  # noqa: E731
    row = {"Brand": name, nb.BRAND_FIELDS["checked"]: b["checked"],
           nb.BRAND_FIELDS["founded"]: float(b["founded"]) if b["founded"] else None,
           nb.BRAND_FIELDS["independent_cert"]: b["independent_cert"],
           nb.BRAND_FIELDS["serious_fda"]: b["serious_fda"] or "not checked",
           nb.BRAND_FIELDS["failed_independent_test"]: tri[b["failed_independent_test"]],
           nb.BRAND_FIELDS["prop65_actions"]: tri[b["prop65_actions"]]}
    for k in ("gmp_third_party", "manufacturer_disclosed", "public_coa"):
        row[nb.BRAND_FIELDS[k]] = yes(b[k])
    return row




class CreatineRegressionTest(unittest.TestCase):
    """Frozen creatine run of 2026-12-12. If the order changed after editing score.py, it's either
    a bug or an intentional methodology change (then update the expectation and tell the user)."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(FIXTURES, "creatine-2026-12.json"), encoding="utf-8") as f:
            cls.data = json.load(f)

    def ranked(self, brands):
        items = score.prepare(json.loads(json.dumps(self.data["items"])))
        w, no_proof = score.weights_for(items, 2026)
        return [p["best"]["brand"] for p in score.rank(score.criteria(items, brands, 2026), w)], no_proof

    def test_top5(self):
        order, no_proof = self.ranked(self.data["brands"])
        self.assertFalse(no_proof)  # NSF certificates
        self.assertEqual(order[:5], ["BPN", "BUBS Naturals", "Thorne", "MegaFood", "Designs For Health"])

    def test_notion_round_trip_gives_same_order(self):
        import notion_brands as nb
        brands = {n: nb.row_to_brand(brand_to_row(n, b)) for n, b in self.data["brands"].items()}
        self.assertEqual(brands, self.data["brands"])
        self.assertEqual(self.ranked(brands)[0], self.ranked(self.data["brands"])[0])


class Omega3RegressionTest(unittest.TestCase):
    """Frozen omega-3 run of 2026-12-25 (fish oil concentrate, $ per 1 g EPA+DHA, by_amount)."""

    def test_order(self):
        with open(os.path.join(FIXTURES, "omega3-2026-12.json"), encoding="utf-8") as f:
            data = json.load(f)
        items = score.prepare(data["items"])
        w, no_proof = score.weights_for(items, 2026)
        order = [p["best"]["brand"] for p in score.rank(score.criteria(items, data["brands"], 2026), w)]
        self.assertFalse(no_proof)
        self.assertEqual(order[:5], ["Theralogix", "Viva Naturals", "Sports Research", "InnovixLabs", "Carlson"])
        self.assertEqual(order[-2:], ["BPN", "Legion"])  # Prop 65 on iHerb — at the end


    def test_high_oxidation_moves_davinci_behind_fresher_oils(self):
        with open(os.path.join(FIXTURES, "omega3-2026-12.json"), encoding="utf-8") as f:
            data = json.load(f)
        measured = {"DaVinci": 17.5, "OmegaVia": 7.4, "Barlean's": 7.34}  # IFOS lot reports, December 2026
        for i in data["items"]:
            if i["brand"] in measured:
                i["totox"] = measured[i["brand"]]
        items = score.prepare(data["items"])
        w, _ = score.weights_for(items, 2026)
        order = [p["best"]["brand"] for p in score.rank(score.criteria(items, data["brands"], 2026), w)]
        self.assertEqual(order[5:8], ["OmegaVia", "Barlean's", "DaVinci"])


class VitaminD3RegressionTest(unittest.TestCase):
    """Frozen vitamin D3 run of 2026-12-26 (1000 and 2000 IU, $ per 2000 IU)."""

    def setUp(self):
        with open(os.path.join(FIXTURES, "vitamin-d3-2026-12.json"), encoding="utf-8") as f:
            self.data = json.load(f)

    def order(self):
        items = score.prepare(self.data["items"])
        w, no_proof = score.weights_for(items, 2026)
        return [p["best"]["brand"] for p in score.rank(score.criteria(items, self.data["brands"], 2026), w)], no_proof

    def test_order(self):
        order, no_proof = self.order()
        self.assertFalse(no_proof)  # USP and NSF certificates
        self.assertEqual(order[:4], ["21st Century", "NatureWise", "Nature Made", "California Gold Nutrition"])

    def test_receipt_notice_would_cost_naturewise_a_place(self):
        self.data["brands"]["NatureWise"]["prop65_actions"] = True
        self.assertGreater(self.order()[0].index("NatureWise"), 1)

    def test_weak_brand_is_flagged(self):
        out = subprocess.run([sys.executable, SCRIPT, os.path.join(FIXTURES, "vitamin-d3-2026-12.json")],
                             capture_output=True, text=True, check=True).stdout
        self.assertIn("Weak brands in the top 10", out)
        self.assertIn("Micro Ingredients (0)", out)


class LabTestsTest(unittest.TestCase):
    def pts(self, tested, failed):
        return round(score.lab_points({"lab_tests": {"tested": tested, "failed": failed}}), 1)

    def test_share_of_failures_not_the_fact(self):
        self.assertEqual([self.pts(14, 1), self.pts(46, 5), self.pts(5, 2), self.pts(50, 20)], [14.2, 12.4, -15, -27.3])

    def test_single_failure_without_a_card(self):
        self.assertAlmostEqual(score.lab_points({"failed_independent_test": True}), -20)
        self.assertEqual(score.lab_points({"failed_independent_test": None}), 0)

    def test_bonus_does_not_add_to_a_certificate(self):
        card = {"lab_tests": {"tested": 14, "failed": 1}}
        self.assertAlmostEqual(score.brand_score(dict(card, independent_cert="nsf_usp"), 2026)[0], 30)
        self.assertAlmostEqual(score.brand_score(dict(card, independent_cert="lab_pass"), 2026)[0], 14.2, 1)

    def test_wrong_counts_are_an_error(self):
        with self.assertRaises(SystemExit):
            self.pts(3, 4)


class SalePriceBaseTest(unittest.TestCase):
    def test_sale_does_not_lower_the_others(self):
        rows = score.criteria(score.prepare([item("Sale", "Sale", "C", 15, 300, regular_price=30),
                                             item("Same", "Same", "C", 30, 300)]), {}, 2026)
        self.assertEqual([r["price"] for r in rows], [100, 100])


class PipeTest(unittest.TestCase):
    @unittest.skipUnless(hasattr(signal, "SIGPIPE"), "POSIX only")
    def test_closed_pipe_gives_no_traceback(self):
        r, w = os.pipe()
        os.close(r)
        p = subprocess.run([sys.executable, SCRIPT, os.path.join(FIXTURES, "omega3-2026-12.json")],
                           stdout=w, stderr=subprocess.PIPE, text=True)
        os.close(w)
        self.assertEqual(p.stderr, "")


class OxidationTest(unittest.TestCase):
    def test_only_above_fifteen(self):
        pen = [score.oxidation_penalty(item("X", "X", "A", 1, 1, **k)) for k in
               ({}, {"totox": None}, {"totox": 5.2}, {"totox": 15}, {"totox": 17.5})]
        self.assertEqual(pen, [0, 0, 0, 0, 10])

    def test_lowers_quality(self):
        rows = score.criteria(score.prepare([item("A", "A", "A", 30, 300), item("B", "B", "A", 30, 300, totox=17.5)]),
                              {}, 2026)
        self.assertEqual([r["quality"] for r in rows], [90, 80])


class PriceDateTest(unittest.TestCase):
    today = datetime.date(2026, 12, 25)

    def flag(self, **k):
        return score.price_date_flag(item("X", "X", "A", 1, 1, **k), self.today)

    def test_flags(self):
        self.assertIsNone(self.flag(price_date="2026-12-25"))
        self.assertIsNone(self.flag(price_date="2026-12-11"))
        self.assertIn("61 days old", self.flag(price_date="2026-10-25"))
        self.assertEqual(self.flag(), "no price_date")

    def test_wrong_format_is_an_error(self):
        with self.assertRaises(SystemExit):
            self.flag(price_date="25.12.2026")


class NearTieTest(unittest.TestCase):
    def ties(self, gap):
        w = {"quality": 100}
        places = [{"best": {"brand": b, "quality": q, "prop65": False}} for b, q in (("A", 70), ("B", 70 - gap))]
        return score.near_ties(places, w)

    def test_threshold(self):
        self.assertTrue(self.ties(1.3))   # Theralogix vs Viva Naturals, December 2026
        self.assertFalse(self.ties(1.6))


class TheanineRegressionTest(unittest.TestCase):
    def test_order(self):
        with open(os.path.join(FIXTURES, "theanine-2026-12.json"), encoding="utf-8") as f:
            data = json.load(f)
        items = score.prepare(data["items"])
        w, _ = score.weights_for(items, 2026)
        order = [p["best"]["brand"] for p in score.rank(score.criteria(items, {}, 2026), w)]
        self.assertEqual(order, ["Sports Research", "California Gold Nutrition", "Doctor's Best",
                                 "Swanson", "Source Naturals"])


class ComplaintsTest(unittest.TestCase):
    def pen(self, themes):
        return score.complaint_penalty(item("X", "X", "C", 1, 1, complaint_themes=themes))

    def test_below_three_is_ignored(self):
        self.assertEqual(self.pen({"fake": 2, "taste": 2}), (0, []))

    def test_serious_outweighs_minor(self):
        self.assertEqual(self.pen({"underfill": 3})[0], 10)
        self.assertEqual(self.pen({"taste": 3})[0], 2)

    def test_caps(self):
        self.assertEqual(self.pen({"fake": 9, "foreign": 9, "taste": 20})[0], 30 + 5)

    def test_serious_five_goes_to_manual_review(self):
        p, flags = self.pen({"spoiled": 5})
        self.assertEqual(p, 20)
        self.assertTrue(flags and "MANUAL REVIEW" in flags[0])

    def test_old_format_still_works(self):
        self.assertEqual(score.complaint_penalty(item("X", "X", "C", 1, 1, complaints_penalty=3)), (3.0, []))

    def test_unknown_theme_is_an_error(self):
        with self.assertRaises(SystemExit):
            self.pen({"clumps": 4})

    def test_penalty_lowers_reviews_score(self):
        base = item("A", "A", "C", 30, 300, reviews=5000)
        bad = dict(base, name="B", brand="B", complaint_themes={"fake": 4})
        rows = score.criteria(score.prepare([base, bad]), {}, 2026)
        self.assertAlmostEqual(rows[0]["reviews"] - rows[1]["reviews"], 15)


class FewReviewsTest(unittest.TestCase):
    def test_penalty_fades_out_at_fifty_reviews(self):
        pen = [score.few_reviews_penalty(item("X", "X", "C", 1, 1, reviews=v)) for v in (0, 25, 50, 5000)]
        self.assertEqual(pen, [30, 15, 0, 0])

    def test_costs_at_most_four_and_a_half_points(self):
        self.assertAlmostEqual(score.FEW_REVIEWS_MAX * score.BASE_WEIGHTS["reviews"] / 100, 4.5)
        self.assertAlmostEqual(score.FEW_REVIEWS_MAX * score.NO_PROOF_WEIGHTS["reviews"] / 100, 4.5)


class RatingFloorTest(unittest.TestCase):
    def test_low_rating_with_many_reviews_is_excluded(self):
        keep, out = score.rating_floor([item("Bad", "Bad", "C", 1, 1, rating=3.9, reviews=150),
                                        item("Few", "Few", "C", 1, 1, rating=3.7, reviews=3),
                                        item("Ok", "Ok", "C", 1, 1, rating=4.0, reviews=900)])
        self.assertEqual([i["name"] for i in out], ["Bad"])
        self.assertEqual([i["name"] for i in keep], ["Few", "Ok"])


class LowShareTest(unittest.TestCase):
    def test_high_share_is_flagged(self):
        data = {"date": "2026-12-12", "brands": {}, "items": [
            item(f"P{k}", f"P{k}", "C", 30 + k, 300, reviews=1000, low_reviews_total=60,
                 complaint_themes={}) for k in range(4)]
            + [item("Worse", "Worse", "C", 25, 300, reviews=1000, low_reviews_total=200, complaint_themes={})]}
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(data, f)
        try:
            out = subprocess.run([sys.executable, SCRIPT, f.name], capture_output=True, text=True,
                                 check=True).stdout
        finally:
            os.unlink(f.name)
        worse = [l for l in out.splitlines() if "Worse" in l and "1–3★" in l][0]
        self.assertIn("HIGH", worse)
        self.assertFalse(any("HIGH" in l for l in out.splitlines() if "P1" in l and "1–3★" in l))


class TheanineNoBrandsTest(unittest.TestCase):
    """Without brand data the script must warn: on this output the quick update keeps places unchanged."""

    def test_warns_about_missing_brands(self):
        out = subprocess.run([sys.executable, SCRIPT, os.path.join(FIXTURES, "theanine-2026-12.json")],
                             capture_output=True, text=True, check=True).stdout
        self.assertIn("no brand data", out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
