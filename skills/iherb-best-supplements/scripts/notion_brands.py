#!/usr/bin/env python3
"""Brand database rows from Notion → the "brands" section of data.json (score.py).

Get the rows by querying the "Supplement Brands" database (query_data_sources, sql mode):
  SELECT * FROM "collection://…"  — and save the response (a list of rows) to a file, e.g. rows.json.
Then:
  python3 scripts/notion_brands.py rows.json                 — prints {"brands": {...}}
  python3 scripts/notion_brands.py rows.json --merge data.json — adds brands to data.json that
                                                               aren't there yet (keeps existing ones)
Unknown values (Notion "not checked", empty) become null: score.py won't penalize them, but will
remind you to check top-12 brands. score.py flags records older than 180 days via the checked field.

The reverse direction (new and rechecked brands → Notion) is done with the Notion tool using the
BRAND_FIELDS table below, and only with the user's consent.

A database with other property names (another language) — add --map map.json. List only what differs;
"brand" is the title property, "values" translates select values to the ones in CERT, FDA and TRI below:
  {"fields": {"brand": "Marke", "checked": "date:Geprüft:start", "founded": "Gegründet"},
   "values": {"ja": "yes", "nein": "no", "nicht geprüft": "not checked"}}
"""
import json
import sys

# score.py field ← Notion property
BRAND_FIELDS = {
    "brand": "Brand",
    "checked": "date:Checked:start",
    "founded": "Founded",
    "independent_cert": "Line certificates",
    "gmp_third_party": "GMP in registry",
    "manufacturer_disclosed": "Manufacturer disclosed",
    "public_coa": "Public COAs",
    "serious_fda": "FDA",
    "failed_independent_test": "Failed test",
    "prop65_actions": "Prop 65 in 5 years",
}
YES = {"__YES__", True, "true", "Yes", "yes"}
CERT = {v: v for v in ("nsf_usp", "lab_pass", "informed", "none")} | {"": "none", None: "none"}
FDA = {v: v for v in ("none", "old", "recent")} | {"not checked": None, "": None, None: None}
TRI = {"yes": True, "no": False, "not checked": None, "": None, None: None}


def row_to_brand(r, fields=BRAND_FIELDS, values=None):
    values = values or {}

    def g(k):
        v = r.get(fields[k])
        return values.get(v, v) if isinstance(v, str) else v
    name = r.get(fields["brand"])
    founded = g("founded")
    return {
        "checked": (g("checked") or "")[:10] or None,
        "founded": int(founded) if founded not in (None, "") else None,
        "independent_cert": pick(CERT, name, "independent_cert", g("independent_cert")),
        "gmp_third_party": g("gmp_third_party") in YES,
        "manufacturer_disclosed": g("manufacturer_disclosed") in YES,
        "public_coa": g("public_coa") in YES,
        "serious_fda": pick(FDA, name, "serious_fda", g("serious_fda")),
        "failed_independent_test": pick(TRI, name, "failed_independent_test", g("failed_independent_test")),
        "prop65_actions": pick(TRI, name, "prop65_actions", g("prop65_actions")),
    }


def pick(allowed, name, field, v):
    """A select value; an unknown one stops the script instead of passing for "not checked"."""
    if v not in allowed:
        sys.exit(f"{name}: unknown value {v!r} in {field}; translate it in --map (values)")
    return allowed[v]


def rows_to_brands(rows, mapping=None):
    """Brands from the rows; stops if the database properties don't match the field names."""
    mapping = mapping or {}
    unknown = set(mapping.get("fields", {})) - set(BRAND_FIELDS)
    if unknown:
        sys.exit(f"--map: unknown fields {', '.join(sorted(unknown))}; use {', '.join(BRAND_FIELDS)}")
    fields = {**BRAND_FIELDS, **mapping.get("fields", {})}
    present = {k for r in rows for k in r}
    missing = [f"{k} ({p})" for k, p in fields.items() if p not in present]
    if rows and missing:
        sys.exit(f"Properties not found in the rows: {', '.join(missing)}. The database uses: "
                 f"{', '.join(sorted(present))}. Match them in --map map.json")
    return {r[fields["brand"]]: row_to_brand(r, fields, mapping.get("values"))
            for r in rows if r.get(fields["brand"])}


def load_rows(path):
    data = json.load(open(path, encoding="utf-8"))
    if isinstance(data, dict):  # the tool response may be wrapped
        data = data.get("rows") or data.get("results") or data.get("data") or []
    return data


def main(argv):
    if not argv:
        sys.exit(__doc__)
    rows = load_rows(argv[0])
    mapping = None
    if "--map" in argv:
        mapping = json.load(open(argv[argv.index("--map") + 1], encoding="utf-8"))
    brands = rows_to_brands(rows, mapping)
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
