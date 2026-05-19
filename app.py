import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Analyse Hotel Hilton Yaoundé",
    page_icon="🏨",
    layout="wide"
)


# ─────────────────────────────────────────────
# CHARGEMENT DES DONNÉES
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv("hilton_yaounde_reviews.csv")
    df["note"] = pd.to_numeric(df["note"], errors="coerce")
    df = df.dropna(subset=["note"])
    return df


df = load_data()

# ─────────────────────────────────────────────
# MENU SIDEBAR
# ─────────────────────────────────────────────
st.sidebar.title("🏨 Hotel Hilton Yaoundé")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "📌 Navigation",
    ["🏠 Accueil", "📊 Statistiques de Base", "📈 Graphiques"]
)
st.sidebar.markdown("---")
st.sidebar.info(f"📝 **{len(df)} avis** analysés\n\n⭐ **Moyenne : {df['note'].mean():.2f} / 5**")

# ══════════════════════════════════════════════
# PAGE 1 : ACCUEIL
# ══════════════════════════════════════════════
if page == "🏠 Accueil":

    st.title("🏨 Analyse des Avis - Hilton Yaoundé")
    st.markdown("---")

    st.markdown("""
    ### 👋 Bienvenue sur le tableau de bord d'analyse !

    Cette application analyse les avis **TripAdvisor** de l'**Hilton Yaoundé**.

    #### 📌 Navigation (menu à gauche) :
    - **📊 Statistiques de Base** : Moyenne, écart-type, médiane, min, max
    - **📈 Graphiques** : Histogramme, Camembert, Boîte à moustaches
    """)

    st.markdown("---")
    st.subheader("🔢 Aperçu Rapide")

    col1, col2, col3 = st.columns(3)
    col1.metric("📝 Total Avis", len(df))
    col2.metric("⭐ Moyenne", f"{df['note'].mean():.2f} / 5")
    col3.metric("📉 Écart-type", f"{df['note'].std():.2f}")

    st.markdown("---")
    st.info("👈 Utilise le menu à gauche pour naviguer entre les pages.")


# ══════════════════════════════════════════════
# PAGE 2 : STATISTIQUES DE BASE
# ══════════════════════════════════════════════
elif page == "📊 Statistiques de Base":

    st.title("📊 Statistiques de Base")
    st.markdown("---")

    # ── MÉTRIQUES PRINCIPALES ──
    st.subheader("📌 Indicateurs Clés")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("⭐ Moyenne", f"{df['note'].mean():.2f}")
    col2.metric("📉 Écart-type", f"{df['note'].std():.2f}")
    col3.metric("🔼 Note Max", f"{int(df['note'].max())}")
    col4.metric("🔽 Note Min", f"{int(df['note'].min())}")
    col5.metric("📊 Médiane", f"{df['note'].median():.1f}")

    st.markdown("---")

    # ── TABLEAU COMPLET ──
    st.subheader("📋 Tableau Complet des Statistiques")

    stats = pd.DataFrame({
        "Statistique": [
            "Nombre d'avis",
            "Moyenne",
            "Écart-type",
            "Variance",
            "Médiane",
            "Note Minimum",
            "Note Maximum",
            "1er Quartile (Q1)",
            "3ème Quartile (Q3)",
            "Intervalle Interquartile (IQR)",
            "Coefficient de variation (%)",
        ],
        "Valeur": [
            len(df),
            round(df["note"].mean(), 2),
            round(df["note"].std(), 2),
            round(df["note"].var(), 2),
            round(df["note"].median(), 2),
            int(df["note"].min()),
            int(df["note"].max()),
            round(df["note"].quantile(0.25), 2),
            round(df["note"].quantile(0.75), 2),
            round(df["note"].quantile(0.75) - df["note"].quantile(0.25), 2),
            round((df["note"].std() / df["note"].mean()) * 100, 2),
        ],
        "Interprétation": [
            "Total des avis collectés",
            "Note moyenne sur 5",
            "Dispersion autour de la moyenne",
            "Carré de l'écart-type",
            "Valeur centrale des notes",
            "Note la plus basse donnée",
            "Note la plus haute donnée",
            "25% des notes sont en dessous",
            "75% des notes sont en dessous",
            "Étendue du milieu 50% des notes",
            "Variabilité relative des notes",
        ]
    })
    st.dataframe(stats, use_container_width=True, hide_index=True)

    st.markdown("---")

    # ── RÉPARTITION DES NOTES ──
    st.subheader("📊 Répartition des Notes")
    repartition = df["note"].value_counts().sort_index().reset_index()
    repartition.columns = ["Note", "Nombre d'avis"]
    repartition["Pourcentage"] = (
                                         repartition["Nombre d'avis"] / len(df) * 100
                                 ).round(2).astype(str) + " %"
    st.dataframe(repartition, use_container_width=True, hide_index=True)

    st.markdown("---")

    # ── APERÇU DONNÉES BRUTES ──
    st.subheader("🗂️ Aperçu des Données Brutes")
    n = st.slider("Nombre de lignes à afficher", min_value=5, max_value=len(df), value=20, step=5)
    st.dataframe(df.head(n), use_container_width=True)


# ══════════════════════════════════════════════
# PAGE 3 : GRAPHIQUES
# ══════════════════════════════════════════════
elif page == "📈 Graphiques":

    st.title("📈 Graphiques d'Analyse")
    st.markdown("---")

    # ── GRAPHIQUE 1 : HISTOGRAMME ──
    st.subheader("1️⃣ Histogramme des Notes")

    fig, ax = plt.subplots(figsize=(10, 5))
    counts = df["note"].value_counts().sort_index()
    bars = ax.bar(counts.index, counts.values, color="steelblue", edgecolor="white", width=0.6)

    # Ajouter les valeurs sur les barres
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.5,
                str(int(bar.get_height())),
                ha='center', va='bottom', fontsize=11, fontweight='bold')

    # Ligne de la moyenne
    ax.axvline(df["note"].mean(), color="red", linestyle="--", linewidth=2,
               label=f"Moyenne : {df['note'].mean():.2f}")

    # Ligne de la médiane
    ax.axvline(df["note"].median(), color="green", linestyle="--", linewidth=2,
               label=f"Médiane : {df['note'].median():.1f}")

    ax.set_title("Histogramme de la distribution des notes", fontsize=14, fontweight='bold')
    ax.set_xlabel("Note", fontsize=12)
    ax.set_ylabel("Nombre d'avis", fontsize=12)
    ax.legend()
    ax.set_xticks(range(1, 6))
    plt.tight_layout()
    st.pyplot(fig)
    st.caption("📌 Chaque barre représente le nombre d'avis pour chaque note (1 à 5)")

    st.markdown("---")

    # ── GRAPHIQUE 2 : CAMEMBERT (PIE CHART) ──
    st.subheader("2️⃣ Répartition des Notes (Camembert)")

    fig, ax = plt.subplots(figsize=(8, 8))
    colors = ['#e74c3c', '#f39c12', '#f1c40f', '#3498db', '#2ecc71']
    wedges, texts, autotexts = ax.pie(
        counts.values,
        labels=[f"{i} étoile{'s' if i > 1 else ''}" for i in counts.index],
        autopct=lambda pct: f'{pct:.1f}%\n({int(pct / 100 * len(df))})',
        startangle=90,
        colors=colors[:len(counts)],
        explode=[0.05] * len(counts)
    )

    for autotext in autotexts:
        autotext.set_fontsize(10)
        autotext.set_fontweight('bold')

    ax.set_title("Répartition des notes (en %)", fontsize=14, fontweight='bold')
    plt.tight_layout()
    st.pyplot(fig)
    st.caption("📌 Part de chaque note dans l'ensemble des avis (pourcentage + nombre d'avis)")

    st.markdown("---")

    # ── GRAPHIQUE 3 : BOÎTE À MOUSTACHES (BOXPLOT) ──
    st.subheader("3️⃣ Boîte à Moustaches des Notes")

    fig, ax = plt.subplots(figsize=(10, 5))
    box = ax.boxplot(df["note"], vert=True, patch_artist=True, widths=0.5)

    # Personnalisation de la boîte
    box['boxes'][0].set_facecolor('lightblue')
    box['boxes'][0].set_edgecolor('steelblue')
    box['boxes'][0].set_linewidth(2)
    box['medians'][0].set_color('red')
    box['medians'][0].set_linewidth(2)
    box['whiskers'][0].set_color('steelblue')
    box['whiskers'][1].set_color('steelblue')
    box['caps'][0].set_color('steelblue')
    box['caps'][1].set_color('steelblue')
    box['fliers'][0].set_marker('o')
    box['fliers'][0].set_markerfacecolor('orange')
    box['fliers'][0].set_markeredgecolor('red')
    box['fliers'][0].set_markersize(8)

    ax.set_title("Boxplot de la distribution des notes", fontsize=14, fontweight='bold')
    ax.set_ylabel("Note", fontsize=12)
    ax.set_xticklabels(["Notes des avis"])
    ax.set_ylim(0, 5.5)

    # Ajouter des annotations
    ax.annotate(f'Médiane: {df["note"].median():.1f}',
                xy=(1, df["note"].median()),
                xytext=(1.2, df["note"].median()),
                fontsize=10, color='red')

    # Ajouter la moyenne
    ax.scatter(1, df["note"].mean(), color='green', s=100, zorder=5,
               marker='D', label=f'Moyenne: {df["note"].mean():.2f}')
    ax.legend()

    plt.tight_layout()
    st.pyplot(fig)

    # Explication du boxplot
    st.markdown("""
    #### 📖 Comprendre la Boîte à Moustaches :
    - **Boîte bleue** : Étendue du 1er au 3ème quartile (50% des données)
    - **Ligne rouge** : Médiane (valeur centrale)
    - **Moustaches** : Étendue normale des données
    - **Diamant vert** : Moyenne
    - **Points oranges** : Valeurs aberrantes (outliers)
    """)

    st.markdown("---")

    # ── STATISTIQUES AVEC BOXPLOT ──
    st.subheader("📊 Détail des statistiques")

    q1 = df["note"].quantile(0.25)
    q3 = df["note"].quantile(0.75)
    iqr = q3 - q1
    borne_inf = q1 - 1.5 * iqr
    borne_sup = q3 + 1.5 * iqr

    stats_box = pd.DataFrame({
        "Statistique": [
            "1er Quartile (Q1)",
            "3ème Quartile (Q3)",
            "Écart Interquartile (IQR)",
            "Borne inférieure",
            "Borne supérieure",
            "Valeurs aberrantes inférieures",
            "Valeurs aberrantes supérieures"
        ],
        "Valeur": [
            f"{q1:.2f}",
            f"{q3:.2f}",
            f"{iqr:.2f}",
            f"{borne_inf:.2f}",
            f"{borne_sup:.2f}",
            f"{sum(df['note'] < borne_inf)} avis",
            f"{sum(df['note'] > borne_sup)} avis"
        ]
    })
    st.dataframe(stats_box, use_container_width=True, hide_index=True)