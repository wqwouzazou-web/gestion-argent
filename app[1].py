
import streamlit as st
import pandas as pd
from datetime import datetime, date
import os

st.set_page_config(page_title="Gestion d'Argent", page_icon="💰", layout="centered")

FILE_PATH = "transactions.csv"

# ---------- Helpers ----------
@st.cache_data
def load_data():
    if os.path.exists(FILE_PATH):
        df = pd.read_csv(FILE_PATH, parse_dates=["date"])
        return df
    return pd.DataFrame(columns=["date", "type", "montant", "description"])

def save_row(row):
    # Append without caching
    exists = os.path.exists(FILE_PATH)
    df = pd.DataFrame([row])
    header = not exists
    df.to_csv(FILE_PATH, mode="a", index=False, header=header)

@st.cache_data
def filter_by_day(df, d: date):
    if df.empty:
        return df
    start = pd.Timestamp(d)
    end = pd.Timestamp(d) + pd.Timedelta(days=1)
    return df[(df["date"] >= start) & (df["date"] < end)]

def money(x):
    try:
        return f"{float(x):,.2f} DA".replace(",", " ")
    except:
        return "0.00 DA"

# ---------- UI ----------
st.title("💼 Application de Gestion d'Argent")

# Load data (not cached for writes)
df_all = load_data()

with st.sidebar:
    st.header("⚙️ Paramètres")
    selected_day = st.date_input("Jour", value=date.today(), help="Choisis le jour pour le résumé.")
    st.markdown("---")
    st.caption("Fichier de données : `transactions.csv` (créé automatiquement)")

    # Download data
    csv_bytes = (df_all.to_csv(index=False)).encode("utf-8")
    st.download_button("⬇️ Télécharger les données (CSV)", data=csv_bytes, file_name="transactions.csv", mime="text/csv")

# Navigation
page = st.radio("Navigation", ["🏠 Accueil", "➕ Ajouter Entrée", "➖ Ajouter Dépense", "📊 Résumé", "🧾 Historique"], horizontal=True)

# Add Income
if page == "➕ Ajouter Entrée":
    st.subheader("Ajouter une Entrée 💰")
    with st.form("form_entree", clear_on_submit=True):
        montant = st.number_input("Montant reçu", min_value=0.0, step=0.5, format="%.2f")
        source = st.text_input("Source ou remarque", placeholder="Client, vente, remboursement...")
        submit = st.form_submit_button("Ajouter")
    if submit:
        if montant <= 0:
            st.warning("Le montant doit être supérieur à 0.")
        else:
            row = {
                "date": datetime.now(),
                "type": "entrée",
                "montant": float(montant),
                "description": source.strip()
            }
            save_row(row)
            st.success(f"Entrée ajoutée : {money(montant)}")
            st.cache_data.clear()

# Add Expense
elif page == "➖ Ajouter Dépense":
    st.subheader("Ajouter une Dépense / Commande 📦")
    with st.form("form_depense", clear_on_submit=True):
        montant = st.number_input("Montant dépensé", min_value=0.0, step=0.5, format="%.2f")
        desc = st.text_input("Commande ou remarque", placeholder="Nom de la commande, fournisseur...")
        submit = st.form_submit_button("Enregistrer")
    if submit:
        if montant <= 0:
            st.warning("Le montant doit être supérieur à 0.")
        else:
            row = {
                "date": datetime.now(),
                "type": "sortie",
                "montant": float(montant),
                "description": desc.strip()
            }
            save_row(row)
            st.success(f"Dépense enregistrée : {money(montant)}")
            st.cache_data.clear()

# Summary
elif page == "📊 Résumé":
    st.subheader(f"Résumé du {selected_day.strftime('%d/%m/%Y')} 📈")
    df_all = load_data()
    df_day = filter_by_day(df_all, selected_day)

    def totals(df):
        entrees = df[df["type"] == "entrée"]["montant"].sum() if not df.empty else 0.0
        sorties = df[df["type"] == "sortie"]["montant"].sum() if not df.empty else 0.0
        reste = entrees - sorties
        return entrees, sorties, reste

    e_d, s_d, r_d = totals(df_day)
    e_all, s_all, r_all = totals(df_all)

    cols = st.columns(3)
    cols[0].metric("Entrées (Jour)", money(e_d))
    cols[1].metric("Dépenses (Jour)", money(s_d))
    cols[2].metric("Reste (Jour)", money(r_d))

    st.markdown("---")
    cols2 = st.columns(3)
    cols2[0].metric("Entrées (Total)", money(e_all))
    cols2[1].metric("Dépenses (Total)", money(s_all))
    cols2[2].metric("Reste (Total)", money(r_all))

    if df_day.empty:
        st.info("Aucune transaction pour ce jour.")
    else:
        st.markdown("### Transactions du jour")
        df_show = df_day.copy()
        df_show["date"] = pd.to_datetime(df_show["date"]).dt.strftime("%Y-%m-%d %H:%M")
        st.dataframe(df_show, use_container_width=True)

# History
elif page == "🧾 Historique":
    st.subheader("Historique des Transactions 🧾")
    df_all = load_data()
    if df_all.empty:
        st.info("Aucune transaction enregistrée pour le moment.")
    else:
        # Filters
        c1, c2 = st.columns(2)
        min_date = pd.to_datetime(df_all["date"]).min().date()
        max_date = pd.to_datetime(df_all["date"]).max().date()
        d1 = c1.date_input("Du", value=min_date, min_value=min_date, max_value=max_date)
        d2 = c2.date_input("Au", value=max_date, min_value=min_date, max_value=max_date)
        if d1 > d2:
            st.warning("La date de début doit être antérieure ou égale à la date de fin.")
        else:
            start = pd.Timestamp(d1)
            end = pd.Timestamp(d2) + pd.Timedelta(days=1)
            df_f = df_all[(df_all["date"] >= start) & (df_all["date"] < end)].copy()
            df_f["date"] = pd.to_datetime(df_f["date"]).dt.strftime("%Y-%m-%d %H:%M")
            st.dataframe(df_f, use_container_width=True)

            # Totals
            entrees = df_f[df_f["type"] == "entrée"]["montant"].sum() if not df_f.empty else 0.0
            sorties = df_f[df_f["type"] == "sortie"]["montant"].sum() if not df_f.empty else 0.0
            reste = entrees - sorties
            st.markdown("---")
            c = st.columns(3)
            c[0].metric("Total Entrées (période)", money(entrees))
            c[1].metric("Total Dépenses (période)", money(sorties))
            c[2].metric("Reste (période)", money(reste))

# Home
else:
    st.write("""        Bienvenue 👋

    Cette application t'aide à gérer l'argent de ton **coffre** au quotidien :
    - **Ajouter** les **entrées** d'argent (revenus).
    - **Ajouter** les **dépenses** pour les **commandes**.
    - Voir les **totaux** et le **reste** chaque jour et sur la période que tu veux.

    💡 Les données sont enregistrées dans un fichier **transactions.csv** dans le même dossier que l'application.
    """)
