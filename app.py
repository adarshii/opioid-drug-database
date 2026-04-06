"""
Opioid Drug Explorer – Streamlit Application
A comprehensive scientific database explorer for opioid pharmacology.
"""

import json
import sys
import io
from pathlib import Path

import streamlit as st
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from db_interface import OpioidDatabase

# Optional RDKit
try:
    from rdkit import Chem
    from rdkit.Chem import Draw
    import base64
    from io import BytesIO
    RDKIT_AVAILABLE = True
except ImportError:
    RDKIT_AVAILABLE = False

# Optional Plotly
try:
    import plotly.express as px
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

@st.cache_resource
def load_db() -> OpioidDatabase:
    return OpioidDatabase()


def mol_image_b64(smiles: str) -> str | None:
    if not RDKIT_AVAILABLE or not smiles:
        return None
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    img = Draw.MolToImage(mol, size=(400, 300))
    buf = BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def df_to_json_bytes(df: pd.DataFrame) -> bytes:
    return df.to_json(orient="records", indent=2).encode("utf-8")


# ---------------------------------------------------------------------------
# Page: Home / Overview
# ---------------------------------------------------------------------------

def page_overview(db: OpioidDatabase):
    st.title("💊 Opioid Drug Database – Overview")
    st.caption("For educational and research purposes only. Not for clinical use.")

    stats = db.get_statistics()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Drugs", stats["total_drugs"])
    c2.metric("Categories", len(stats["categories"]))
    c3.metric("DEA Schedules", len(stats["dea_schedules"]))
    c4.metric("Avg MW (g/mol)", stats["avg_molecular_weight_g_mol"])

    st.divider()
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("Drugs by Category")
        cat_df = pd.DataFrame(
            list(stats["categories"].items()), columns=["Category", "Count"]
        ).sort_values("Count", ascending=False)
        if PLOTLY_AVAILABLE:
            fig = px.bar(cat_df, x="Category", y="Count", color="Category",
                         color_discrete_sequence=px.colors.qualitative.Pastel)
            fig.update_layout(showlegend=False, xaxis_tickangle=-20)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.bar_chart(cat_df.set_index("Category"))

    with col_b:
        st.subheader("DEA Schedule Distribution")
        sched_df = pd.DataFrame(
            list(stats["dea_schedules"].items()), columns=["Schedule", "Count"]
        ).sort_values("Schedule")
        if PLOTLY_AVAILABLE:
            fig2 = px.pie(sched_df, names="Schedule", values="Count",
                          color_discrete_sequence=px.colors.qualitative.Safe)
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.bar_chart(sched_df.set_index("Schedule"))

    st.divider()
    st.subheader("Potency Relative to Morphine (log scale)")
    pot_data = [
        {"Drug": d["name"], "Potency": d["potency_relative_to_morphine"]}
        for d in db._drugs if d.get("potency_relative_to_morphine") is not None
    ]
    if pot_data:
        pot_df = pd.DataFrame(pot_data).sort_values("Potency", ascending=False)
        if PLOTLY_AVAILABLE:
            fig3 = px.bar(pot_df, x="Drug", y="Potency", log_y=True,
                          color="Potency", color_continuous_scale="Reds")
            fig3.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.bar_chart(pot_df.set_index("Drug"))


# ---------------------------------------------------------------------------
# Page: Drug Explorer
# ---------------------------------------------------------------------------

def page_explorer(db: OpioidDatabase):
    st.title("🔬 Drug Explorer")

    selected = st.selectbox("Select a drug:", db.drug_names)
    drug = db.get_drug(selected)
    if not drug:
        st.error("Drug not found.")
        return

    st.markdown(f"## {drug['name']}")
    st.caption(f"Category: **{drug.get('category', 'N/A')}** | DEA Schedule: **{drug.get('dea_schedule', 'N/A')}**")

    tab_id, tab_chem, tab_pk, tab_clin, tab_safety, tab_metab, tab_inter = st.tabs([
        "Identity", "Chemical", "Pharmacokinetics", "Clinical", "Safety", "Metabolism", "Interactions"
    ])

    with tab_id:
        col1, col2 = st.columns([1, 2])
        with col1:
            img = mol_image_b64(drug.get("smiles", ""))
            if img:
                st.image(f"data:image/png;base64,{img}", caption="Molecular Structure")
            else:
                st.info("RDKit not available – structure image unavailable.")
        with col2:
            st.markdown(f"**IUPAC Name:** {drug.get('iupac_name', 'N/A')}")
            st.markdown(f"**CAS Number:** {drug.get('cas_number', 'N/A')}")
            st.markdown(f"**Molecular Formula:** {drug.get('molecular_formula', 'N/A')}")
            st.markdown(f"**PubChem CID:** {drug.get('pubchem_cid', 'N/A')}")
            st.markdown(f"**DrugBank ID:** {drug.get('drugbank_id', 'N/A')}")
            st.code(drug.get("smiles", ""), language=None)
            cid = drug.get("pubchem_cid")
            if cid:
                st.markdown(f"[View on PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/{cid})")
            st.markdown("**Common Names:** " + ", ".join(drug.get("common_names", [])))

    with tab_chem:
        cols = st.columns(3)
        fields = [
            ("Molecular Weight", f"{drug.get('molecular_weight_g_mol', 'N/A')} g/mol"),
            ("LogP", drug.get("logP", "N/A")),
            ("pKa", drug.get("pKa", "N/A")),
            ("Melting Point", f"{drug.get('melting_point_c', 'N/A')} °C"),
            ("Water Solubility", f"{drug.get('water_solubility_mg_L', 'N/A')} mg/L"),
            ("HB Donors", drug.get("hydrogen_bond_donors", "N/A")),
            ("HB Acceptors", drug.get("hydrogen_bond_acceptors", "N/A")),
            ("Rotatable Bonds", drug.get("rotatable_bonds", "N/A")),
            ("Polar Surface Area", f"{drug.get('polar_surface_area_A2', 'N/A')} Å²"),
        ]
        for i, (label, val) in enumerate(fields):
            cols[i % 3].metric(label, val)

    with tab_pk:
        hl = drug.get("half_life_hours", {})
        ba = drug.get("bioavailability_percent", {})
        oa = drug.get("onset_of_action_minutes", {})
        st.markdown(f"**Half-life:** {hl.get('value', 'N/A')} h (range: {hl.get('range', 'N/A')})")
        st.markdown(f"**Bioavailability:** {ba.get('value', 'N/A')}% via {ba.get('route', 'N/A')}")
        st.markdown(f"**Onset of Action:** {oa.get('value', 'N/A')} min via {oa.get('route', 'N/A')}")
        st.markdown(f"**Duration of Action:** {drug.get('duration_of_action_hours', 'N/A')} h")
        st.markdown(f"**Potency vs Morphine:** {drug.get('potency_relative_to_morphine', 'N/A')}×")
        st.markdown(f"**Protein Binding:** {drug.get('protein_binding_percent', 'N/A')}%")
        st.markdown(f"**Volume of Distribution:** {drug.get('volume_of_distribution_L_kg', 'N/A')} L/kg")

    with tab_clin:
        d_oral = drug.get("typical_oral_dose_mg")
        d_iv = drug.get("typical_iv_dose_mg")
        st.markdown(f"**Oral Dose:** {d_oral['value'] + ' ' + d_oral['unit'] if d_oral else 'N/A'}")
        st.markdown(f"**IV Dose:** {d_iv['value'] + ' ' + d_iv['unit'] if d_iv else 'N/A'}")
        st.markdown(f"**Max Daily Dose:** {drug.get('maximum_daily_dose_mg', 'N/A')} mg")
        st.markdown(f"**Approved:** {drug.get('approved_year', 'N/A')}")
        st.subheader("Primary Indications")
        for item in drug.get("primary_indications", []):
            st.markdown(f"- {item}")
        st.subheader("Off-label Uses")
        for item in drug.get("off_label_uses", []):
            st.markdown(f"- {item}")
        st.subheader("Withdrawal Symptoms")
        for item in drug.get("withdrawal_symptoms", []):
            st.markdown(f"- {item}")

    with tab_safety:
        rec = drug.get("receptor_selectivity", {})
        c1, c2, c3 = st.columns(3)
        c1.metric("μ (Mu)", rec.get("mu", "N/A"))
        c2.metric("κ (Kappa)", rec.get("kappa", "N/A"))
        c3.metric("δ (Delta)", rec.get("delta", "N/A"))
        st.markdown(f"**Respiratory Depression Risk:** {drug.get('respiratory_depression_risk', 'N/A')}")
        st.markdown(f"**Abuse Potential:** {drug.get('abuse_potential', 'N/A')}")
        st.markdown(f"**Physical Dependence Potential:** {drug.get('physical_dependence_potential', 'N/A')}")
        st.markdown(f"**LD50 (rat):** {drug.get('overdose_ld50_mg_kg', 'N/A')} mg/kg")
        st.markdown(f"**Therapeutic Index:** {drug.get('therapeutic_index', 'N/A')}")
        st.markdown(f"**Reversal Agent:** {drug.get('reversal_agent', 'N/A')}")
        st.subheader("Common Side Effects")
        for item in drug.get("side_effects_common", []):
            st.markdown(f"- {item}")
        st.subheader("Serious Side Effects")
        for item in drug.get("side_effects_serious", []):
            st.markdown(f"- ⚠️ {item}")

    with tab_metab:
        st.markdown(f"**Primary Pathway:** {drug.get('primary_metabolic_pathway', 'N/A')}")
        st.markdown(f"**CYP Enzymes:** {', '.join(drug.get('cyp_enzymes_involved', [])) or 'None'}")
        st.markdown(f"**Renal Excretion:** {drug.get('renal_excretion_percent', 'N/A')}%")
        st.subheader("Active Metabolites")
        for item in drug.get("active_metabolites", []):
            st.markdown(f"- {item}")

    with tab_inter:
        st.subheader("Major Drug Interactions")
        for item in drug.get("major_drug_interactions", []):
            st.markdown(f"- {item}")
        st.subheader("Contraindications")
        for item in drug.get("contraindications", []):
            st.markdown(f"- ⛔ {item}")
        st.subheader("Mechanism of Action")
        st.info(drug.get("mechanism_of_action", "N/A"))
        st.subheader("Data Sources")
        for src in drug.get("data_sources", []):
            st.markdown(f"- {src}")


# ---------------------------------------------------------------------------
# Page: Compare Drugs
# ---------------------------------------------------------------------------

def page_compare(db: OpioidDatabase):
    st.title("⚖️ Compare Drugs")

    selected = st.multiselect("Select 2–4 drugs to compare:", db.drug_names,
                               default=db.drug_names[:2], max_selections=4)
    if len(selected) < 2:
        st.info("Please select at least 2 drugs.")
        return

    compare_fields = [
        ("Category", "category"),
        ("DEA Schedule", "dea_schedule"),
        ("MW (g/mol)", "molecular_weight_g_mol"),
        ("LogP", "logP"),
        ("Potency vs Morphine", "potency_relative_to_morphine"),
        ("Protein Binding %", "protein_binding_percent"),
        ("Resp. Depression Risk", "respiratory_depression_risk"),
        ("Abuse Potential", "abuse_potential"),
        ("Physical Dependence", "physical_dependence_potential"),
        ("Therapeutic Index", "therapeutic_index"),
        ("LD50 (mg/kg)", "overdose_ld50_mg_kg"),
        ("Half-life (h)", None),
        ("Bioavailability %", None),
        ("Reversal Agent", "reversal_agent"),
        ("Approved Year", "approved_year"),
    ]

    rows = []
    for label, field in compare_fields:
        row = {"Property": label}
        for name in selected:
            drug = db.get_drug(name)
            if drug is None:
                row[name] = "N/A"
            elif field is not None:
                row[name] = drug.get(field, "N/A")
            elif label == "Half-life (h)":
                hl = drug.get("half_life_hours", {})
                row[name] = f"{hl.get('value', '?')} ({hl.get('range', '?')})" if isinstance(hl, dict) else "N/A"
            elif label == "Bioavailability %":
                ba = drug.get("bioavailability_percent", {})
                row[name] = f"{ba.get('value', '?')}% ({ba.get('route', '?')})" if isinstance(ba, dict) else "N/A"
        rows.append(row)

    df = pd.DataFrame(rows).set_index("Property")
    st.dataframe(df, use_container_width=True)


# ---------------------------------------------------------------------------
# Page: Search & Filter
# ---------------------------------------------------------------------------

def page_search(db: OpioidDatabase):
    st.title("🔍 Search & Filter")

    with st.sidebar:
        st.subheader("Filters")
        q = st.text_input("Search (name / brand / IUPAC):", "")
        cat_opts = ["All"] + db.categories
        cat_sel = st.selectbox("Category:", cat_opts)
        sched_opts = ["All", "I", "II", "III", "IV", "V", "Not scheduled"]
        sched_sel = st.selectbox("DEA Schedule:", sched_opts)
        abuse_opts = ["All", "None", "Low", "Moderate", "High", "Very High"]
        abuse_sel = st.selectbox("Abuse Potential:", abuse_opts)
        pot_min, pot_max = st.slider("Potency range (vs Morphine):", 0.0, 10000.0, (0.0, 10000.0))

    results = db._drugs

    if q:
        results = [d for d in results if q.lower() in d["name"].lower()
                   or any(q.lower() in cn.lower() for cn in d.get("common_names", []))
                   or q.lower() in d.get("iupac_name", "").lower()]
    if cat_sel != "All":
        results = [d for d in results if d.get("category") == cat_sel]
    if sched_sel != "All":
        results = [d for d in results if d.get("dea_schedule") == sched_sel]
    if abuse_sel != "All":
        results = [d for d in results if d.get("abuse_potential") == abuse_sel]

    results = [d for d in results
               if d.get("potency_relative_to_morphine") is None
               or pot_min <= d["potency_relative_to_morphine"] <= pot_max]

    st.markdown(f"**{len(results)} drug(s) found.**")

    if not results:
        st.warning("No drugs match your criteria.")
        return

    display_cols = ["name", "category", "dea_schedule", "molecular_weight_g_mol",
                    "potency_relative_to_morphine", "abuse_potential",
                    "respiratory_depression_risk", "reversal_agent"]
    rows = [{col: d.get(col, "N/A") for col in display_cols} for d in results]
    df = pd.DataFrame(rows).rename(columns={
        "name": "Name", "category": "Category", "dea_schedule": "DEA",
        "molecular_weight_g_mol": "MW (g/mol)", "potency_relative_to_morphine": "Potency",
        "abuse_potential": "Abuse", "respiratory_depression_risk": "Resp. Risk",
        "reversal_agent": "Reversal"
    })
    st.dataframe(df, use_container_width=True)

    csv_bytes = df_to_csv_bytes(df)
    json_bytes = df_to_json_bytes(df)
    col1, col2 = st.columns(2)
    col1.download_button("⬇️ Download CSV", csv_bytes, "opioid_results.csv", "text/csv")
    col2.download_button("⬇️ Download JSON", json_bytes, "opioid_results.json", "application/json")


# ---------------------------------------------------------------------------
# Page: Data Validation
# ---------------------------------------------------------------------------

def page_validation(db: OpioidDatabase):
    st.title("✅ Data Validation")

    with st.spinner("Running validation…"):
        v = db.validate()

    if v["valid"]:
        st.success("All required fields present – no errors found.")
    else:
        st.error(f"{len(v['errors'])} error(s) found.")

    col1, col2 = st.columns(2)
    col1.metric("Errors", len(v["errors"]))
    col2.metric("Warnings", len(v["warnings"]))

    if v["errors"]:
        st.subheader("Errors")
        for e in v["errors"]:
            st.markdown(f"- 🔴 {e}")

    if v["warnings"]:
        with st.expander(f"Warnings ({len(v['warnings'])})"):
            for w in v["warnings"]:
                st.markdown(f"- 🟡 {w}")

    st.subheader("Field Completeness")
    comp_df = (
        pd.DataFrame(list(v["completeness"].items()), columns=["Field", "Completeness (%)"])
        .sort_values("Completeness (%)", ascending=False)
    )
    if PLOTLY_AVAILABLE:
        fig = px.bar(comp_df, x="Field", y="Completeness (%)",
                     color="Completeness (%)", color_continuous_scale="Greens",
                     range_color=[0, 100])
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.dataframe(comp_df, use_container_width=True)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(
        page_title="Opioid Drug Explorer",
        page_icon="💊",
        layout="wide",
    )

    db = load_db()

    pages = {
        "🏠 Overview": page_overview,
        "🔬 Drug Explorer": page_explorer,
        "⚖️ Compare Drugs": page_compare,
        "🔍 Search & Filter": page_search,
        "✅ Data Validation": page_validation,
    }

    with st.sidebar:
        st.title("💊 Opioid DB")
        st.caption(f"{len(db)} drugs loaded")
        choice = st.radio("Navigate:", list(pages.keys()))

    pages[choice](db)


if __name__ == "__main__":
    main()

