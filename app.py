"""Masrouf (مصروف) - assistant de budget étudiant."""
from budget import budget_stats
from datetime import date

import pandas as pd
import streamlit as st

import classifier
import db
from parser import parse_expense

st.set_page_config(page_title="Masrouf", page_icon="💰", layout="centered")
db.init_db()


# ---------- Logique métier ----------


@st.cache_resource
def get_model(version):
    return classifier.train(db.get_corrections(), save=False)


# ---------- Etat ----------
if "model_version" not in st.session_state:
    st.session_state.model_version = 0
model = get_model(st.session_state.model_version)

# ---------- Interface ----------
st.title("💰 Masrouf مصروف")
st.caption("Écris une dépense en une phrase : « taxi 6 dinars », « sandwich 4,5 »")

# Budget mensuel
with st.sidebar:
    st.header("Paramètres")
    new_budget = st.number_input(
        "Budget du mois (DT)", min_value=10.0, value=db.get_budget(), step=10.0
    )
    if new_budget != db.get_budget():
        db.set_budget(new_budget)
        st.rerun()
budget = db.get_budget()

# Saisie
with st.form("saisie", clear_on_submit=True):
    text = st.text_input("Nouvelle dépense", placeholder="ex : taxi 6 dinars")
    submitted = st.form_submit_button("Ajouter")

if submitted:
    parsed = parse_expense(text)
    if parsed is None:
        st.error("Je n'ai pas trouvé de montant. Exemple : « café 2,5 ».")
    else:
        amount, label = parsed
        cat, conf = classifier.predict(model, label)
        db.add_expense(label, amount, cat)
        st.success(f"{amount:.2f} DT : {label} → {cat} ({conf:.0%})")

expenses = db.list_expenses()
stats = budget_stats(budget, expenses)

# Indicateurs
c1, c2, c3 = st.columns(3)
c1.metric("Dépensé", f"{stats['spent']:.2f} DT")
c2.metric("Reste", f"{stats['remaining']:.2f} DT")
c3.metric("Par jour possible", f"{stats['per_day']:.2f} DT")

# Alerte de rythme
if expenses:
    if stats["will_overrun"]:
        st.warning(
            f"⚠️ À ce rythme ({stats['avg_per_day']:.2f} DT/jour), tu dépenseras "
            f"environ {stats['projected']:.0f} DT ce mois-ci, soit plus que ton "
            f"budget de {budget:.0f} DT."
        )
    else:
        st.info(
            f"✅ À ce rythme, tu finiras le mois à environ "
            f"{stats['projected']:.0f} DT sur {budget:.0f} DT."
        )

# Graphique par catégorie
if expenses:
    df = pd.DataFrame(expenses)
    st.subheader("Où part ton argent")
    st.bar_chart(df.groupby("category")["amount"].sum())

    # Liste + correction de catégorie
    st.subheader("Dépenses du mois")
    for e in expenses:
        col1, col2, col3, col4 = st.columns([2.5, 1.2, 2, 0.8])
        col1.write(f"{e['day']} · {e['label']}")
        col2.write(f"{e['amount']:.2f} DT")
        current = e["category"]
        new_cat = col3.selectbox(
            "catégorie",
            classifier.CATEGORIES,
            index=classifier.CATEGORIES.index(current),
            key=f"cat_{e['id']}",
            label_visibility="collapsed",
        )
        if new_cat != current:
            db.update_category(e["id"], new_cat)
            db.add_correction(e["label"], new_cat)
            st.session_state.model_version += 1  # ré-entraîne l'IA
            st.rerun()
        if col4.button("🗑️", key=f"del_{e['id']}"):
            db.delete_expense(e["id"])
            st.rerun()
else:
    st.info("Aucune dépense ce mois-ci. Ajoute la première ci-dessus !")