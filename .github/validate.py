"""Check a downloaded dataset without contacting the registries."""

import csv
import hashlib
import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import unquote

import yaml
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PROGRAMS = {
    "nsf": "nsf_certified_for_sport",
    "informed_sport": "informed_sport",
    "usp": "usp_verified",
}


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def read_json(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def read_table(name):
    with (DATA / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def cell(value):
    if value is None:
        return ""
    if isinstance(value, list):
        return "; ".join(value)
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def check_files():
    dictionary = read_json("fields.json")
    csv_files = set(dictionary["tables"])
    names = {
        "data/" + name
        for name in csv_files
        | {"fields.json", "specifications.json", "brands.json", "audit_summary.json"}
    }
    names |= {"schema/specifications.schema.json", "CITATION.cff"}
    actual = {
        (p.relative_to(ROOT)).as_posix()
        for d in (DATA, ROOT / "schema")
        for p in d.rglob("*")
        if p.is_file()
    }
    require(actual == names - {"CITATION.cff"}, "Unexpected or missing data or schema file")
    manifest = ""
    for name in sorted(names):
        raw = (ROOT / name).read_bytes()
        require(
            not re.search(
                r"amazon|amzn\.|iherb|[?&]tag=|\bB0[A-Z0-9]{8}\b|\basin\b|\b(?:price|price_usd|stock|rating|inventory)\b|\$\s*\d|file://|/Users/",
                unquote(raw.decode()),
                re.I,
            ),
            f"Commercial or private data in {name}",
        )
        manifest += f"{hashlib.sha256(raw).hexdigest()}  {name}\n"
    require(manifest == (ROOT / "SHA256SUMS").read_text(), "Checksum mismatch")
    columns = set()
    for table in csv_files:
        with (DATA / table).open(encoding="utf-8", newline="") as f:
            columns.update(next(csv.reader(f)))
    require(columns == dictionary["columns"].keys(), "Field dictionary mismatch")


def check_history(specs):
    last = {}
    transitions = []
    for row in read_table("certification_checks.csv"):
        key = row["spec_id"], row["program"]
        status = row["status"]
        require(
            status in ("listed", "not_found")
            and (status == "listed" or row["search_term"].strip()),
            f"Invalid result for {key}",
        )
        day = date.fromisoformat(row["checked_on"])
        require(row["batch_id"][:10] == day.isoformat(), f"Invalid batch for {key}")
        order = (day, int(row["batch_id"][11:] or "1"))
        if key in last:
            previous_order, previous = last[key]
            require(order > previous_order, f"Repeated or unordered observation for {key}")
            if previous["status"] != status:
                changes = {
                    k: row[k] for k in ("spec_id", "program", "batch_id", "checked_on", "status")
                }
                changes.update(
                    {"previous_" + k: previous[k] for k in ("batch_id", "checked_on", "status")}
                )
                transitions.append(changes)
        last[key] = order, row
    require(transitions == read_table("certification_changes.csv"), "Change history mismatch")
    require(len(last) == 3 * len(specs), "Unexpected number of latest checks")
    for spec in specs:
        for key, name in PROGRAMS.items():
            _, latest = last[spec["spec_id"], key]
            check = spec["certifications"][name]
            require(
                all(cell(v) == latest[k] for k, v in check.items()),
                f"Latest check mismatch for {spec['spec_id']} {key}",
            )
    oldest = min(order[0] for order, _ in last.values())
    if (date.today() - oldest).days > 35:
        print(
            f"::warning::Oldest current registry observation was on {oldest}. Check the review queue."
        )


def check_spec(spec, flat):
    values = {k: v for k, v in spec.items() if k not in ("gtins", "certifications", "label_facts")}
    for k, v in spec["label_facts"].items():
        values["label_" + k if k in ("source_url", "checked_on") else k] = v
    certs = spec["certifications"]
    values["official_listings_count"] = certs["official_listings_count"]
    for key, name in PROGRAMS.items():
        values[key + "_status"] = certs[name]["status"]
        values[key + "_checked_on"] = certs[name]["checked_on"]
        values[key + "_url"] = certs[name]["official_url"]
    for k in ("gtin14", "evidence", "evidence_url", "nih_dsld_id"):
        values[k if k == "gtin14" else "gtin_" + k] = [cell(code[k]) for code in spec["gtins"]]
    require(
        {k: cell(v) for k, v in values.items()} == flat,
        f"Specification CSV mismatch for {spec['spec_id']}",
    )


def main():
    check_files()
    document = read_json("specifications.json")
    schema = json.loads((ROOT / "schema/specifications.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(document)
    specs = document["specifications"]
    require(
        len(specs) == len({s["spec_id"] for s in specs}) == document["counts"]["specifications"],
        "Invalid spec IDs or counts",
    )
    for spec, flat in zip(specs, read_table("specifications.csv"), strict=True):
        check_spec(spec, flat)
    brands = read_json("brands.json")
    audit = read_json("audit_summary.json")
    for meta in (brands, audit):
        require(
            all(document[k] == meta[k] for k in ("version", "as_of", "license")),
            "Inconsistent snapshot metadata",
        )
    require(
        [{k: cell(v) for k, v in row.items()} for row in brands["brands"]]
        == read_table("brands.csv"),
        "Brand CSV mismatch",
    )
    require(
        sum(int(r["count"]) for r in read_table("category_benchmarks.csv"))
        == len(specs)
        == audit["totals"]["specifications"],
        "Inconsistent totals",
    )
    require(
        yaml.safe_load((ROOT / "CITATION.cff").read_text())["version"] == document["version"],
        "Citation version mismatch",
    )
    check_history(specs)
    print(
        f"Verified {len(specs)} specifications and {len(brands['brands'])} brands in {document['version']}."
    )


if __name__ == "__main__":
    main()
