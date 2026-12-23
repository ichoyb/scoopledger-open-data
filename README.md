# ScoopLedger Open Sports Nutrition Dataset

Compare US creatine and protein powder labels by pack size, flavor and normalized ingredient content. Follow each specification through dated lookups in NSF Certified for Sport, Informed Sport and USP Verified.

Start with [specifications.csv](data/specifications.csv) for a spreadsheet or [specifications.json](data/specifications.json) for nested evidence. The [audit summary](data/audit_summary.json) gives the snapshot date, sample size and program totals. See the [field dictionary](data/fields.json) for units, keys and missing values.

## What a row means

One specification represents a particular product, form, flavor and package. Multiple sizes can match the same registry entry. Counts describe the tracked sample, and a brand may have both matching and unmatched specifications. Use individual check dates when comparing observations across products.

| Files | Unit of observation | How to use them |
| --- | --- | --- |
| [Specifications CSV](data/specifications.csv) · [JSON](data/specifications.json) | One specification | Compare label values and latest results. Join on `spec_id`. |
| [Registry checks](data/certification_checks.csv) | One specification, program and batch | Inspect queries, observation dates and official links, including repeat checks. |
| [Observed changes](data/certification_changes.csv) | Two successive checks with different results | Look up both batch IDs in the checks table. A header alone means there are no observed transitions. |
| [Brands CSV](data/brands.csv) · [JSON](data/brands.json) | One brand | Compare coverage and the range of label and registry dates. Join on `brand_slug`. |
| [Category benchmarks](data/category_benchmarks.csv) | One creatine form or protein type | Compare groups with their sample sizes and medians. |

### Interpreting registry checks

A `listed` result links to a matching public entry observed on the check date. A `not_found` result records a completed search without a match for that query. It cannot establish that a product lacks certification or that a prior certification was withdrawn. A change in search terms or registry coverage can also change what is found.

Checks are planned monthly. `as_of` is the most recent label or registry observation in the snapshot. For the oldest current check within a brand, use `oldest_cert_checked_on`. Batches on the same day follow numeric suffix order, with the unsuffixed batch first. Each snapshot includes the history for the specifications in that snapshot.

### Label calculations and identifiers

The label source is the brand or the [NIH Dietary Supplement Label Database](https://dsld.od.nih.gov/). Barcode evidence has a separate source. `nih_dsld_id` identifies a label source, while `gtin_nih_dsld_id` identifies a barcode reference. In JSON the latter is stored within each item in `gtins`. Read GTINs as text to preserve leading zeroes. An empty field means the value is unavailable or does not apply.

- **Creatine units** = grams per serving × servings per container ÷ 5.
- **Protein units** = net weight in grams × protein grams per serving ÷ serving weight in grams ÷ 25.
- **Protein percentage** = 100 × protein grams per serving ÷ serving weight in grams.
- **Non-protein grams** = serving weight in grams − protein grams per serving.

These units are for comparing label quantities. Nothing here is medical advice.

## Example

Use Python's standard library from the repository root to list the last NSF observations for creatine powders.

```python
import csv

with open("data/specifications.csv", encoding="utf-8", newline="") as stream:
    for row in csv.DictReader(stream):
        if row["category"] == "creatine" and row["kind"] == "powder":
            print(row["spec_id"], row["nsf_checked_on"], row["nsf_status"], row["nsf_url"])
```

## Reproducibility and attribution

Use a [tagged release](https://github.com/ichoyb/scoopledger-open-data/releases) to reproduce an analysis. See the [JSON Schema](schema/specifications.schema.json) and [SHA-256 checksums](SHA256SUMS). Run `shasum -a 256 -c SHA256SUMS` from the repository root to check the files.

The dataset excludes retailer offers, ratings, product images and affiliate links. See the [verification methodology](https://scoopledger.com/methodology/) and the [interactive audit](https://scoopledger.com/audit/).

Published by [ScoopLedger](https://scoopledger.com/), operated by [AIJI Tech](https://aiji-tech.com). Licensed under [CC BY 4.0](LICENSE). Please credit ScoopLedger, identify the [dataset version](CITATION.cff), link to the license and describe any changes. Send corrections with a specification ID and source link to [hello@scoopledger.com](mailto:hello@scoopledger.com).
