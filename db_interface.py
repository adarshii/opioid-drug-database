"""
OpioidDatabase - Python interface for the comprehensive opioid drug database.

Usage:
    db = OpioidDatabase()
    morphine = db.get_drug("Morphine")
    opiates = db.filter_by(category="Natural Opioid")
    stats = db.get_statistics()
"""

import json
import statistics
from pathlib import Path
from typing import Any, Optional


class OpioidDatabase:
    """
    Interface for querying and analyzing the opioid drug database.

    Loads data/opioids_comprehensive.json and provides methods for
    searching, filtering, and exporting drug records.
    """

    def __init__(self, data_path: Optional[str] = None):
        """
        Initialize the database, loading from JSON on first access.

        Args:
            data_path: Optional path to opioids_comprehensive.json.
                       Defaults to data/opioids_comprehensive.json
                       relative to this file.
        """
        if data_path is None:
            self._data_path = Path(__file__).parent / "data" / "opioids_comprehensive.json"
        else:
            self._data_path = Path(data_path)
        self._data: Optional[dict] = None

    def _load_data(self) -> dict:
        """Load and cache JSON database."""
        if self._data is None:
            with open(self._data_path, "r", encoding="utf-8") as f:
                self._data = json.load(f)
        return self._data

    @property
    def _drugs(self) -> list:
        return self._load_data()["drugs"]

    def get_drug(self, name: str) -> Optional[dict]:
        """
        Get a drug by exact name (case-insensitive).

        Args:
            name: Drug name to look up.

        Returns:
            Drug dict or None if not found.
        """
        name_lower = name.lower()
        for drug in self._drugs:
            if drug["name"].lower() == name_lower:
                return drug
        return None

    def search(self, query: str) -> list:
        """
        Search drugs by name, common_names, or IUPAC name (partial match).

        Args:
            query: Case-insensitive search string.

        Returns:
            List of matching drug dicts.
        """
        q = query.lower()
        results = []
        for drug in self._drugs:
            if (q in drug["name"].lower()
                    or q in drug.get("iupac_name", "").lower()
                    or any(q in cn.lower() for cn in drug.get("common_names", []))):
                results.append(drug)
        return results

    def filter_by(self, **criteria) -> list:
        """
        Filter drugs by exact property values.

        Args:
            **criteria: Field name / value pairs to filter on.

        Returns:
            List of drug dicts matching ALL criteria.

        Examples:
            db.filter_by(dea_schedule="II")
            db.filter_by(category="Synthetic Opioid")
            db.filter_by(abuse_potential="High")
        """
        results = []
        for drug in self._drugs:
            if all(drug.get(k) == v for k, v in criteria.items()):
                results.append(drug)
        return results

    def filter_by_potency_range(self, min_potency: float, max_potency: float) -> list:
        """
        Return drugs with potency_relative_to_morphine in [min_potency, max_potency].

        Args:
            min_potency: Minimum potency (inclusive).
            max_potency: Maximum potency (inclusive).

        Returns:
            List of matching drug dicts.
        """
        results = []
        for drug in self._drugs:
            p = drug.get("potency_relative_to_morphine")
            if p is not None and min_potency <= p <= max_potency:
                results.append(drug)
        return results

    def get_statistics(self) -> dict:
        """
        Return aggregate statistics across all drugs.

        Returns:
            Dict with keys: total_drugs, categories, dea_schedules,
            avg_molecular_weight, potency_stats, completeness_score.
        """
        drugs = self._drugs

        # Category counts
        categories: dict = {}
        for d in drugs:
            c = d.get("category", "Unknown")
            categories[c] = categories.get(c, 0) + 1

        # DEA schedule counts
        schedules: dict = {}
        for d in drugs:
            s = d.get("dea_schedule", "Unknown")
            schedules[s] = schedules.get(s, 0) + 1

        # Molecular weight
        weights = [d["molecular_weight_g_mol"] for d in drugs if d.get("molecular_weight_g_mol")]
        avg_mw = round(statistics.mean(weights), 2) if weights else None

        # Potency stats
        potencies = [d["potency_relative_to_morphine"] for d in drugs
                     if d.get("potency_relative_to_morphine") is not None]
        potency_stats = {}
        if potencies:
            potency_stats = {
                "min": min(potencies),
                "max": max(potencies),
                "mean": round(statistics.mean(potencies), 2),
                "median": round(statistics.median(potencies), 2),
                "count": len(potencies),
            }

        # Completeness
        validation = self.validate()
        completeness_score = round(
            sum(validation["completeness"].values()) / max(len(validation["completeness"]), 1), 2
        )

        return {
            "total_drugs": len(drugs),
            "categories": categories,
            "dea_schedules": schedules,
            "avg_molecular_weight_g_mol": avg_mw,
            "potency_stats": potency_stats,
            "completeness_score_percent": completeness_score,
        }

    def validate(self) -> dict:
        """
        Run data integrity checks.

        Returns:
            Dict with keys:
              - valid (bool)
              - errors (list of str)
              - warnings (list of str)
              - completeness (dict mapping field_name -> % filled)
        """
        drugs = self._drugs
        errors = []
        warnings = []

        required_fields = [
            "name", "molecular_formula", "molecular_weight_g_mol",
            "dea_schedule", "category", "mechanism_of_action",
        ]

        range_checks = {
            "molecular_weight_g_mol": (100, 600),
            "logP": (-5, 10),
            "hydrogen_bond_donors": (0, 20),
            "hydrogen_bond_acceptors": (0, 20),
            "protein_binding_percent": (0, 100),
            "renal_excretion_percent": (0, 100),
            "bioavailability_percent": (0, 100),
        }

        valid_dea = {"I", "II", "III", "IV", "V", "Not scheduled"}
        valid_categories = {
            "Natural Opioid", "Semi-synthetic Opioid", "Synthetic Opioid",
            "Mixed Agonist-Antagonist", "Opioid Antagonist",
        }

        # Collect all field names across all drugs
        all_fields: set = set()
        for drug in drugs:
            all_fields.update(drug.keys())

        field_fill_counts: dict = {f: 0 for f in all_fields}

        for drug in drugs:
            name = drug.get("name", "<unknown>")

            # Required fields
            for field in required_fields:
                if not drug.get(field):
                    errors.append(f"{name}: missing required field '{field}'")

            # DEA schedule
            dea = drug.get("dea_schedule")
            if dea and dea not in valid_dea:
                errors.append(f"{name}: invalid dea_schedule '{dea}'")

            # Category
            cat = drug.get("category")
            if cat and cat not in valid_categories:
                warnings.append(f"{name}: unrecognized category '{cat}'")

            # Range checks
            for field, (lo, hi) in range_checks.items():
                val = drug.get(field)
                if isinstance(val, (int, float)) and not (lo <= val <= hi):
                    warnings.append(f"{name}: {field}={val} outside expected range [{lo}, {hi}]")

            # Count filled fields
            for field in all_fields:
                if drug.get(field) is not None:
                    field_fill_counts[field] += 1

        n = len(drugs)
        completeness = {
            field: round(count / n * 100, 1) if n else 0.0
            for field, count in field_fill_counts.items()
        }

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "completeness": completeness,
        }

    def to_dataframe(self):
        """
        Return a pandas DataFrame with one row per drug (scalar fields only).

        Returns:
            pandas.DataFrame
        """
        import pandas as pd

        scalar_fields = [
            "name", "molecular_formula", "molecular_weight_g_mol", "logP", "pKa",
            "melting_point_c", "water_solubility_mg_L", "hydrogen_bond_donors",
            "hydrogen_bond_acceptors", "rotatable_bonds", "polar_surface_area_A2",
            "duration_of_action_hours", "potency_relative_to_morphine",
            "protein_binding_percent", "volume_of_distribution_L_kg",
            "dea_schedule", "category", "maximum_daily_dose_mg",
            "overdose_ld50_mg_kg", "therapeutic_index",
            "respiratory_depression_risk", "abuse_potential",
            "physical_dependence_potential", "renal_excretion_percent",
            "mechanism_of_action", "approved_year", "reversal_agent",
        ]

        rows = []
        for drug in self._drugs:
            row = {f: drug.get(f) for f in scalar_fields}
            # Flatten nested half_life_hours
            hl = drug.get("half_life_hours")
            row["half_life_hours_value"] = hl.get("value") if isinstance(hl, dict) else None
            row["half_life_hours_range"] = hl.get("range") if isinstance(hl, dict) else None
            # Flatten bioavailability
            ba = drug.get("bioavailability_percent")
            row["bioavailability_percent_value"] = ba.get("value") if isinstance(ba, dict) else None
            row["bioavailability_route"] = ba.get("route") if isinstance(ba, dict) else None
            rows.append(row)

        return pd.DataFrame(rows)

    def export_json(self, path: str, drugs: Optional[list] = None) -> None:
        """
        Export drugs to a JSON file.

        Args:
            path: Output file path.
            drugs: List of drug dicts to export. Defaults to all drugs.
        """
        data = self._load_data()
        export_data = {
            "metadata": data["metadata"],
            "drugs": drugs if drugs is not None else data["drugs"],
        }
        with open(path, "w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)

    def export_csv(self, path: str, drugs: Optional[list] = None) -> None:
        """
        Export drugs to a CSV file (scalar fields only).

        Args:
            path: Output file path.
            drugs: List of drug dicts to export. Defaults to all drugs.
        """
        import pandas as pd

        df = self.to_dataframe()
        if drugs is not None:
            names = {d["name"] for d in drugs}
            df = df[df["name"].isin(names)]
        df.to_csv(path, index=False)

    @property
    def drug_names(self) -> list:
        """Return sorted list of all drug names."""
        return sorted(d["name"] for d in self._drugs)

    @property
    def categories(self) -> list:
        """Return sorted list of unique categories."""
        return sorted({d.get("category", "") for d in self._drugs} - {""})

    def __len__(self) -> int:
        """Return number of drugs in database."""
        return len(self._drugs)

    def __repr__(self) -> str:
        return f"OpioidDatabase(drugs={len(self)}, path='{self._data_path}')"


if __name__ == "__main__":
    db = OpioidDatabase()
    print(f"Loaded {len(db)} drugs")
    print("Categories:", db.categories)
    stats = db.get_statistics()
    print("Statistics:", json.dumps(stats, indent=2))
    validation = db.validate()
    print(f"Valid: {validation['valid']}, Errors: {len(validation['errors'])}, "
          f"Warnings: {len(validation['warnings'])}")
