# opioid-drug-database

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/streamlit-1.28%2B-red)
![License](https://img.shields.io/badge/license-MIT-green)

> **⚠️ Disclaimer:** For educational and research purposes only. Not for clinical use without professional guidance.

## Overview

A comprehensive, structured database of 22 opioid compounds covering natural, semi-synthetic, synthetic, and antagonist opioids. The project includes:

- **65 KB JSON database** with 100+ fields per drug
- **Python API** (`OpioidDatabase`) for querying, filtering, and exporting
- **Streamlit web app** with 5 interactive pages

---

## Features

- 22 opioid drugs with scientific and clinical data
- Chemical properties: MW, logP, pKa, SMILES, InChI, molecular formula
- Pharmacokinetics: half-life, bioavailability, Vd, protein binding
- Clinical data: DEA schedule, dosing, indications, approved year
- Safety: LD50, therapeutic index, respiratory depression risk, abuse potential
- Metabolism: CYP enzymes, active metabolites, renal excretion
- Drug interactions and contraindications
- Receptor selectivity (μ, κ, δ)
- Molecular structure viewer (RDKit)
- Search, filter, compare, and export (CSV / JSON)

---

## Database Schema (Key Fields)

| Field | Type | Description |
|---|---|---|
| `name` | string | Pharmaceutical name |
| `common_names` | list | Brand / street names |
| `cas_number` | string | CAS registry number |
| `smiles` | string | SMILES notation |
| `molecular_weight_g_mol` | float | MW in g/mol |
| `logP` | float | Lipophilicity |
| `half_life_hours` | object | `{value, range}` |
| `potency_relative_to_morphine` | float | Morphine = 1.0 |
| `dea_schedule` | string | I / II / III / IV / V / Not scheduled |
| `category` | string | Natural / Semi-synthetic / Synthetic / Mixed / Antagonist |
| `abuse_potential` | string | None / Low / Moderate / High / Very High |
| `respiratory_depression_risk` | string | None → Extreme |
| `receptor_selectivity` | object | `{mu, kappa, delta}` selectivity |
| `cyp_enzymes_involved` | list | Metabolising CYP enzymes |
| `reversal_agent` | string | Overdose reversal agent |

Full schema: [`data/opioids_metadata.yaml`](data/opioids_metadata.yaml)

---

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run Streamlit app
streamlit run app.py

# Or use the Python API directly
python db_interface.py
```

---

## Python API

```python
from db_interface import OpioidDatabase

db = OpioidDatabase()
print(len(db))              # 22

# Lookup
morphine = db.get_drug("Morphine")
print(morphine["potency_relative_to_morphine"])  # 1.0

# Search
results = db.search("oxy")   # partial match on name/brand/IUPAC

# Filter
schedule_ii = db.filter_by(dea_schedule="II")
synthetic = db.filter_by(category="Synthetic Opioid")

# Potency range
mid_range = db.filter_by_potency_range(1, 100)

# Stats
stats = db.get_statistics()
# {'total_drugs': 22, 'categories': {...}, 'dea_schedules': {...}, ...}

# Validate
v = db.validate()
print(v["valid"], len(v["errors"]), len(v["warnings"]))

# Export
df = db.to_dataframe()
db.export_csv("out.csv")
db.export_json("out.json")
```

---

## Streamlit App Pages

| Page | Description |
|---|---|
| 🏠 Overview | DB stats, category bar chart, DEA schedule pie, potency chart |
| 🔬 Drug Explorer | Select drug → tabbed view of all properties + structure image |
| ⚖️ Compare Drugs | Side-by-side comparison of 2–4 drugs |
| 🔍 Search & Filter | Text search + filter by category/schedule/abuse; CSV/JSON export |
| ✅ Data Validation | Completeness metrics, errors, warnings per field |

---

## Drugs Included

| # | Drug | Category | DEA |
|---|---|---|---|
| 1 | Morphine | Natural Opioid | II |
| 2 | Heroin (Diacetylmorphine) | Semi-synthetic | I |
| 3 | Codeine | Natural Opioid | II |
| 4 | Oxycodone | Semi-synthetic | II |
| 5 | Hydrocodone | Semi-synthetic | II |
| 6 | Fentanyl | Synthetic | II |
| 7 | Carfentanil | Synthetic | I |
| 8 | Sufentanil | Synthetic | II |
| 9 | Alfentanil | Synthetic | II |
| 10 | Remifentanil | Synthetic | II |
| 11 | Buprenorphine | Semi-synthetic | III |
| 12 | Methadone | Synthetic | II |
| 13 | Tramadol | Synthetic | IV |
| 14 | Tapentadol | Synthetic | II |
| 15 | Hydromorphone | Semi-synthetic | II |
| 16 | Oxymorphone | Semi-synthetic | II |
| 17 | Meperidine (Pethidine) | Synthetic | II |
| 18 | Naloxone | Opioid Antagonist | Not scheduled |
| 19 | Naltrexone | Opioid Antagonist | Not scheduled |
| 20 | Nalbuphine | Mixed Agonist-Antagonist | Not scheduled |
| 21 | Butorphanol | Mixed Agonist-Antagonist | IV |
| 22 | Pentazocine | Mixed Agonist-Antagonist | IV |

---

## Data Sources

- [PubChem](https://pubchem.ncbi.nlm.nih.gov/)
- [DrugBank](https://www.drugbank.ca/)
- [FDA Drug Labels](https://www.accessdata.fda.gov/scripts/cder/daf/)
- [WHO Model Formulary](https://www.who.int/medicines/publications/essentialmedicines/)
- [SAMHSA Treatment Guidelines](https://www.samhsa.gov/)
- [DEA Drug Scheduling](https://www.dea.gov/drug-information/drug-scheduling)
- Goodman & Gilman's Pharmacology (13th ed.)

---

## Contributing

1. Fork the repository
2. Add or update drug data in `data/opioids_comprehensive.json`
3. Run `python db_interface.py` to validate
4. Submit a pull request with data sources cited

---

## License

MIT License. See [LICENSE](LICENSE) for details.
