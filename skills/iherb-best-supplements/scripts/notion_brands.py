#!/usr/bin/env python3
"""Brand database rows from Notion → the "brands" section of data.json (score.py).

Get the rows by querying the «Supplement Brands» database (query_data_sources, sql mode):
  SELECT * FROM "collection://…"  — and save the response (a list of rows) to a file, e.g. rows.json.
Then:
  python3 scripts/notion_brands.py rows.json                 — prints {"brands": {...}}
  python3 scripts/notion_brands.py rows.json --merge data.json — adds brands to data.json that
                                                               aren't there yet (keeps existing ones)
Unknown values (Notion «не проверено», empty) become null: score.py won't penalize them, but will
remind you to check top-12 brands. score.py flags records older than 180 days via the checked field.

The reverse direction (new and rechecked brands → Notion) is done with the Notion tool using the
BRAND_FIELDS table below, and only with the user's consent. Notion property names and select values
are Russian and must match exactly.
"""
import json
import sys

# score.py field ← Notion property
BRAND_FIELDS = {
    "checked": "date:Проверено:start",
    "founded": "Основан",
    "independent_cert": "Сертификаты линейки",
    "gmp_third_party": "GMP в реестре",
    "manufacturer_disclosed": "Производитель раскрыт",
    "public_coa": "Публичные COA",
    "serious_fda": "FDA",
    "failed_independent_test": "Провал теста",
    "prop65_actions": "Prop 65 за 5 лет",
}
YES = {"__YES__", True, "true", "Yes", "yes"}
TRI = {"да": True, "нет": False, "не проверено": None, "": None, None: None}


def row_to_brand(r):
    g = lambda k: r.get(BRAND_FIELDS[k])  # noqa: E731
    fda = g("serious_fda")
    founded = g("founded")
    return {
        "checked": (g("checked") or "")[:10] or None,
        "founded": int(founded) if founded not in (None, "") else None,
        "independent_cert": g("independent_cert") or "none",
        "gmp_third_party": g("gmp_third_party") in YES,
        "manufacturer_disclosed": g("manufacturer_disclosed") in YES,
        "public_coa": g("public_coa") in YES,
        "serious_fda": fda if fda in ("none", "old", "recent") else None,
        "failed_independent_test": TRI.get(g("failed_independent_test")),
        "prop65_actions": TRI.get(g("prop65_actions")),
    }


def load_rows(path):
    data = json.load(open(path, encoding="utf-8"))
    if isinstance(data, dict):  # the tool response may be wrapped
        data = data.get("rows") or data.get("results") or data.get("data") or []
    return data


def main(argv):
    if not argv:
        sys.exit(__doc__)
    rows = load_rows(argv[0])
    brands = {r["Бренд"]: row_to_brand(r) for r in rows if r.get("Бренд")}
    if "--merge" in argv:
        target = argv[argv.index("--merge") + 1]
        d = json.load(open(target, encoding="utf-8"))
        have = d.setdefault("brands", {})
        added = [b for b in brands if b not in have]
        for b in added:
            have[b] = brands[b]
        json.dump(d, open(target, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"Added from the database: {len(added)} ({', '.join(added) or '—'}); already present: {len(brands) - len(added)}")
    else:
        print(json.dumps({"brands": brands}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
