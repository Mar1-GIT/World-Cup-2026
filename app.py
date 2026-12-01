import streamlit as st
import pandas as pd
from PIL import Image
import io, base64

# -----------------------------

# Configuration de la page

# -----------------------------

st.set_page_config(
page_title="Coupe du Monde 2026",
layout =None
)

# -----------------------------
# Logo et Titre

logo = Image.open("assets/logo.png")

col1, col2 = st.columns([2, 1])
with col1:
    st.markdown(
        "<h1 style='text-align:center;'>Coupe du Monde 2026</h1>",
        unsafe_allow_html=True,
    )
with col2:
    st.image(logo, width=70)

# -----------------------------
# Bannière

# -----------------------------

banniere = Image.open("assets/banniere.png")

st.markdown(
    """
    <style>
    [data-testid="stImage"] img {
        width: 100%;
        max-height: 350px;
        object-fit: cover;
        object-position: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.image(banniere, use_container_width=True)

st.divider()




# -----------------------------

# Chargement des données

# -----------------------------

matchs = pd.read_csv("donnees/brutes/matchs.csv")
buteurs = pd.read_csv("donnees/brutes/buteurs.csv")

# -----------------------------

# Statistiques générales

# -----------------------------

total_buts = (
matchs["buts_domicile"].fillna(0)
+ matchs["buts_exterieur"].fillna(0)
).sum()

meilleur_buteur = buteurs.sort_values(
"buts",
ascending=False
).iloc[0]

col1, col2 = st.columns(2)

with col1:
    st.metric(
    label="⚽ Total de buts",
    value=int(total_buts)
    )

with col2:
    st.metric(
    label="🥇 Meilleur buteur",
    value=meilleur_buteur["joueur"],
    delta=f'{int(meilleur_buteur["buts"])} buts'
    )

st.divider()

# -----------------------------

# Visualisations

# -----------------------------

def show_zoomed_image(path, zoom=1.2):
    img = Image.open(path)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    # set image displayed width to (100% / zoom) then scale it up visually by transform:scale(zoom)
    html = f"""
    <div style='width:100%;display:flex;justify-content:center;'>
    <img src='data:image/png;base64,{b64}' style='width:calc(100%/{zoom});transform:scale({zoom});transform-origin:center;display:block;' />
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


# Boutons dans la sidebar (restent toujours visibles)
with st.sidebar:
    st.subheader("Sélectionne un graphique")
    btn1 = st.button("🏆 Classement complet")
    btn2 = st.button("⚽ Classement des buteurs")
    btn3 = st.button("🔥 Total buts marqués par équipe")
    btn4 = st.button("🔥 Moyennes buts Marqués -> Meilleures attaques")
    btn5 = st.button("🛡️ Total buts encaissés")
    btn6 = st.button("🛡️ Moyenne de but encaissés : Pires Défenses")
    btn7 = st.button("1/16")
    btn8 = st.button("1/8")
    btn9 = st.button("1/4")
    btn10 = st.button("Demi-finale")
    btn11 = st.button("🥉Troisième place")
    btn12 = st.button("🥇Finale")
# Afficher le graphique correspondant (toujours en dessous, jamais recouvert)
if btn1:
    show_zoomed_image("figures/Classement_complet.png", zoom=1.2)
elif btn2:
    show_zoomed_image("figures/Meilleurs_buteurs.png", zoom=1.2)
elif btn3:
    show_zoomed_image("figures/Total_buts_equipes.png", zoom=1.2)
elif btn4:
    show_zoomed_image("figures/Moyenne_buts_marqués.png", zoom=1.2)
elif btn5:
    show_zoomed_image("figures/Total_buts_encaisses.png", zoom=1.2)
elif btn6:
    show_zoomed_image("figures/Moyenne_buts_encaisses.png", zoom=1.2)
elif btn7:
    show_zoomed_image("figures/Seiziemes.png", zoom=1.2)
elif btn8:
    show_zoomed_image("figures/Huitiemes.png", zoom=1.2)
elif btn9:
    show_zoomed_image("figures/Quarts.png", zoom=1.2)
elif btn10:
    show_zoomed_image("figures/Demi_finales.png", zoom=1.2)
elif btn11:
    show_zoomed_image("figures/Troisieme_place.png", zoom=1.2)
elif btn12:
    show_zoomed_image("figures/Finale.png", zoom=1.2)