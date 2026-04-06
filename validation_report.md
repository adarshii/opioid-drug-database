# Opioid Database – Validation Report

**Generated:** 2026-04-06  
**Total drugs:** 22  
**Overall completeness:** 91.75%  
**Errors:** 0  
**Warnings:** 0  

---

## Summary

The database contains **22 drugs** across **5 categories**. All required fields are present (0 errors). Null values exist only for fields that are genuinely unknown (e.g., LD50 for ultra-potent agents where human data is unavailable or unethical to obtain).

## Statistics

| Metric | Value |
|---|---|
| Total drugs | 22 |
| Overall completeness | 91.75% |
| Avg molecular weight | 327.92 g/mol |
| Potency range (vs Morphine) | 0.1 – 10000 |
| Potency median | 2.75 |

## Categories

| Category | Count |
|---|---|
| Natural Opioid | 2 |
| Semi-synthetic Opioid | 6 |
| Synthetic Opioid | 9 |
| Opioid Antagonist | 2 |
| Mixed Agonist-Antagonist | 3 |

## DEA Schedules

| Schedule | Count |
|---|---|
| I | 2 |
| II | 13 |
| III | 1 |
| IV | 3 |
| Not scheduled | 3 |

## Field Completeness

| Field | Completeness (%) |
|---|---|
| off_label_uses | 100.0 |
| pubchem_cid | 100.0 |
| hydrogen_bond_acceptors | 100.0 |
| respiratory_depression_risk | 100.0 |
| side_effects_common | 100.0 |
| contraindications | 100.0 |
| reversal_agent | 100.0 |
| hydrogen_bond_donors | 100.0 |
| cas_number | 100.0 |
| common_names | 100.0 |
| molecular_weight_g_mol | 100.0 |
| data_sources | 100.0 |
| rotatable_bonds | 100.0 |
| onset_of_action_minutes | 100.0 |
| polar_surface_area_A2 | 100.0 |
| active_metabolites | 100.0 |
| category | 100.0 |
| iupac_name | 100.0 |
| bioavailability_percent | 100.0 |
| primary_indications | 100.0 |
| medical_uses | 100.0 |
| logP | 100.0 |
| major_drug_interactions | 100.0 |
| abuse_potential | 100.0 |
| inchi | 100.0 |
| molecular_formula | 100.0 |
| mechanism_of_action | 100.0 |
| withdrawal_symptoms | 100.0 |
| receptor_selectivity | 100.0 |
| name | 100.0 |
| half_life_hours | 100.0 |
| smiles | 100.0 |
| primary_metabolic_pathway | 100.0 |
| approved_year | 100.0 |
| physical_dependence_potential | 100.0 |
| cyp_enzymes_involved | 100.0 |
| xlogp3 | 100.0 |
| duration_of_action_hours | 100.0 |
| side_effects_serious | 100.0 |
| dea_schedule | 100.0 |
| volume_of_distribution_L_kg | 95.5 |
| pKa | 95.5 |
| drugbank_id | 95.5 |
| potency_relative_to_morphine | 90.9 |
| protein_binding_percent | 90.9 |
| renal_excretion_percent | 77.3 |
| melting_point_c | 77.3 |
| typical_iv_dose_mg | 72.7 |
| maximum_daily_dose_mg | 63.6 |
| typical_oral_dose_mg | 59.1 |
| water_solubility_mg_L | 54.5 |
| therapeutic_index | 50.0 |
| overdose_ld50_mg_kg | 31.8 |
| boiling_point_c | 0.0 |

## Errors

✅ No errors found.

## Warnings

✅ No warnings.

## Known Limitations


- `overdose_ld50_mg_kg` is null for several drugs (carfentanil, sufentanil, etc.) where human LD50 data is unavailable or the compound is too dangerous to study directly.
- `therapeutic_index` is null for some drugs due to insufficient published data.
- `boiling_point_c` is null for most drugs as many decompose before boiling.
- Potency values for mixed agonist-antagonists are approximate due to non-linear dose-response curves.
- Pharmacokinetic data represents typical adult values; significant inter-individual variability exists due to CYP polymorphisms.

## Data Sources


- PubChem: https://pubchem.ncbi.nlm.nih.gov/
- DrugBank: https://www.drugbank.ca/
- FDA Drug Labels: https://www.accessdata.fda.gov/scripts/cder/daf/
- WHO Model Formulary: https://www.who.int/medicines/publications/essentialmedicines/
- SAMHSA: https://www.samhsa.gov/
- DEA Drug Scheduling: https://www.dea.gov/drug-information/drug-scheduling
- Goodman & Gilman's Pharmacology, 13th Edition
