# ScoopLedger Open Sports Nutrition Dataset

Public, price-free dataset of normalized Supplement Facts label metrics and dated official third-party certification registry lookups for US creatine and protein powder specifications, published by [ScoopLedger](https://scoopledger.com/).

- **Version**: `1.0.0` (as of `2026-12-15`)
- **Coverage**: `89` active specifications (`43` creatine, `46` protein powder) across `35` brands
- **Official Registry Listings**: `38` of `89` (`42.7%`) — `17` in NSF Certified for Sport, `21` in Informed Sport, `0` in USP Verified
- **License**: [CC-BY-4.0](LICENSE)
- **Live Interactive Ledgers**:
  - [Full Creatine Ledger](https://scoopledger.com/creatine/compare/) · [Full Protein Ledger](https://scoopledger.com/protein/compare/)
  - [Third-Party Certification Ledger](https://scoopledger.com/certifications/) · [Brand Verification Directory](https://scoopledger.com/brands/)
  - [2026 Label & Certification Audit](https://scoopledger.com/audit/) · [Free Supplement Label Calculator](https://scoopledger.com/calculator/)
  - [Verification Methodology](https://scoopledger.com/methodology/)

---

## Files

| Path | Description |
| --- | --- |
| `data/specifications.csv` | Flat table of all `89` verified specifications (normalized 5 g creatine / 25 g protein units, protein %, non-protein grams/scoop, label source URL, dated NSF/Informed Sport/USP checks, and ScoopLedger brand page URL). |
| `data/specifications.json` | Typed JSON representation of `data/specifications.csv` including exact `search_term` strings used for `not_found` lookups. |
| `data/brands.csv` / `data/brands.json` | Brand-level rollup across all `35` tracked brands with product lines, certification counts by program, and latest check date. |
| `data/audit_summary.json` | Aggregate label math medians and certification rates by program, category, protein type, and creatine form (mirrors [scoopledger.com/audit/](https://scoopledger.com/audit/)). |
| `schema/specifications.schema.json` | JSON Schema (Draft 2020-12) for `data/specifications.json`. |

---

## Key Calculations

All figures are computed directly from official brand-site product pages or [NIH DSLD](https://dsld.od.nih.gov/) Supplement Facts labels — never from retailer listings:

- **Creatine in 5 g units** = `(creatine_grams_per_serving × servings_per_container) / 5`
- **Protein in 25 g units** = `(net_weight_grams × protein_grams_per_serving / serving_size_grams) / 25`
- **Protein %** = `(protein_grams_per_serving / serving_size_grams) × 100`
- **Non-protein grams per serving** = `serving_size_grams - protein_grams_per_serving`

### Official Certification Semantics

Each specification is checked individually (matching exact product, size, flavor, and form) directly against three public registries:

1. **NSF Certified for Sport** (`nsfsport.com`)
2. **Informed Sport** (`sport.wetestyoutrust.com`)
3. **USP Verified** (`quality-supplements.org`)

- `listed`: the specification appeared in the program's public directory on `checked_on` (`official_url` links to the public listing).
- `not_found`: the specification did not appear in the program's public directory for `search_term` on `checked_on`.

---

## Quick Start

### Python (`pandas`)

```python
import pandas as pd

df = pd.read_csv("data/specifications.csv")
protein = df[df["category"] == "protein"].sort_values("protein_percent", ascending=False)
print(protein[["brand", "product_line", "protein_percent", "nsf_status", "informed_sport_status"]].head(10))
```

### Command line (`jq`)

```bash
jq '.specifications[] | select(.certifications.nsf_certified_for_sport.status == "listed") | {brand, product_line, category}' data/specifications.json
```

---

## Scope & Boundaries

- **No commercial data**: This dataset contains **no prices, no stock status, no customer ratings, no product images, and no affiliate links**.
- **No health or efficacy claims**: Only verifiable Supplement Facts math and dated public registry records are published.
- **Nothing here is medical advice.**

---

## Attribution & Citation

Licensed under [Creative Commons Attribution 4.0 International (CC-BY-4.0)](LICENSE). If you use or reference this dataset in research, articles, benchmarks, or tools, please attribute **ScoopLedger** with a link to `https://scoopledger.com/`.

```bibtex
@dataset{scoopledger_open_dataset_2026,
  author       = {{ScoopLedger}},
  title        = {ScoopLedger Open Sports Nutrition Label and Official Certification Dataset},
  year         = {2026},
  version      = {1.0.0},
  publisher    = {AIJI Tech},
  url          = {https://scoopledger.com/audit/}
}
```

Operated by [AIJI Tech](https://aiji-tech.com). Questions or label corrections: `hello@scoopledger.com`.
