import requests
from io import BytesIO
import matplotlib.image as mpimg
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from pathlib import Path

TEAM_ISO = {
    "Mexico":               "mx", "South Africa":        "za",
    "South Korea":          "kr", "Czechia":             "cz",
    "Canada":               "ca", "Bosnia":  "ba",
    "United States":        "us", "Paraguay":            "py",
    "Qatar":                "qa", "Switzerland":         "ch",
    "Brazil":               "br", "Morocco":             "ma",
    "Haiti":                "ht", "Scotland":            "gb-sct",
    "Australia":            "au", "Turkey":              "tr",
    "Germany":              "de", "Curaçao":             "cw",
    "Netherlands":          "nl", "Japan":               "jp",
    "Ivory Coast":          "ci", "Ecuador":             "ec",
    "Sweden":               "se", "Tunisia":             "tn",
    "Spain":                "es", "Cape Verde":  "cv",
    "Belgium":              "be", "Egypt":               "eg",
    "Saudi Arabia":         "sa", "Uruguay":             "uy",
    "Iran":                 "ir", "New Zealand":         "nz",
    "France":               "fr", "Senegal":             "sn",
    "Iraq":                 "iq", "Norway":              "no",
    "Argentina":            "ar", "Algeria":             "dz",
    "Austria":              "at", "Jordan":              "jo",
    "Portugal":             "pt", "Congo DR":            "cd",
    "England":              "gb-eng", "Croatia":         "hr",
    "Ghana":                "gh", "Panama":              "pa",
    "Uzbekistan":           "uz", "Colombia":            "co",
}



# --- Fonctions ---
def get_iso(team_name):
    return TEAM_ISO.get(team_name)

def charger_drapeau(iso_code, hauteur=20):
    url = f"https://flagcdn.com/h{hauteur}/{iso_code}.png"
    try:
        response = requests.get(url, timeout=5)
        img = mpimg.imread(BytesIO(response.content), format="png")
        return img
    except:
        return None
    


def plot_team_ranking(data, x_label, output_path, title, team_col="team", value_col=None):
    import matplotlib.pyplot as plt
    import matplotlib.image as mpimg

    if not isinstance(data, pd.DataFrame):
        data = pd.DataFrame(data)

    if team_col not in data.columns:
        raise ValueError(f"La colonne '{team_col}' est absente.")

    if value_col is None:
        numeric_cols = data.select_dtypes(include=["number"]).columns.tolist()
        if not numeric_cols:
            raise ValueError("Aucune colonne numérique détectée.")
        if "goals" in numeric_cols:
            value_col = "goals"
        elif "value" in numeric_cols:
            value_col = "value"
        else:
            value_col = numeric_cols[0]

    if value_col not in data.columns:
        raise ValueError(f"La colonne '{value_col}' est absente.")

    df = data[[team_col, value_col]].copy()
    df.columns = ["team", "value"]
    df = df.dropna(subset=["team", "value"]).sort_values("value", ascending=False).reset_index(drop=True)

    team_iso = globals().get("TEAM_ISO", {})
    flags = globals().get("drapeaux", {})

    for team in df["team"].astype(str).tolist():
        if team in flags:
            continue

        iso_code = None
        if "get_iso" in globals():
            iso_code = get_iso(team)
        elif team in team_iso:
            iso_code = team_iso[team]

        if iso_code:
            try:
                response = requests.get(f"https://flagcdn.com/h20/{iso_code}.png", timeout=5)
                flags[team] = mpimg.imread(BytesIO(response.content), format="png")
            except Exception:
                flags[team] = None
        else:
            flags[team] = None

    globals()["drapeaux"] = flags

    n = len(df)
    fig, ax = plt.subplots(figsize=(14, max(9, n * 0.45)))

    teams = df["team"].astype(str).tolist()
    values = df["value"].astype(float).tolist()

    FLAG_OFFSET = -2.2
    TEXT_OFFSET = -1.2
    max_value = max(values) if values else 0

    for i, (team, value) in enumerate(zip(teams, values)):
        couleur = "#FFD700" if value == max_value else "#4682B4"

        ax.barh(
            i,
            value,
            color=couleur,
            edgecolor="#333333",
            linewidth=0.8,
            height=0.7
        )

        if float(value).is_integer():
            val_label = str(int(value))
        else:
            val_label = f"{value:.2f}"

        ax.text(
            value + 0.1,
            i,
            val_label,
            va="center",
            ha="left",
            fontsize=10,
            fontweight="bold"
        )

        ax.text(
            TEXT_OFFSET,
            i,
            team,
            va="center",
            ha="right",
            fontsize=9
        )

        img = flags.get(team)
        if img is not None:
            imagebox = OffsetImage(img, zoom=0.55)
            ab = AnnotationBbox(
                imagebox,
                (FLAG_OFFSET, i),
                frameon=False,
                box_alignment=(1, 0.5)
            )
            ax.add_artist(ab)

    ax.set_yticks([])
    ax.set_xlabel(x_label, fontsize=11)
    ax.set_title(title, fontsize=9, fontweight="bold", pad=15)
    ax.set_xlim(FLAG_OFFSET - 1, max_value + 1.5)
    ax.invert_yaxis()
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.xaxis.grid(True, linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)

    plt.tight_layout()
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300)
    plt.show()




def afficher_phase(df, phase, nom_fichier):

    matchs = df[df["phase"] == phase].copy()

    if len(matchs) == 0:
        print(f"Aucun match pour {phase}")
        return

    n = len(matchs)

    fig, ax = plt.subplots(figsize=(11, 0.9*n + 1.8))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, n)
    ax.axis("off")

    plt.title(
        phase.replace("_", " "),
        fontsize=18,
        fontweight="bold",
        pad=20
    )

    for i, (_, match) in enumerate(matchs.iterrows()):

        y = n - i - 0.5

        equipe1 = match["equipe_domicile"]
        equipe2 = match["equipe_exterieure"]

        statut = match["statut"]

        if statut == "TERMINE":

            b1 = int(match["buts_domicile"])
            b2 = int(match["buts_exterieur"])

    # Couleurs vainqueur / perdant
            if match["duree"] == "PENALTY_SHOOTOUT":

                tab_home = match["penalties"].get("home", 0)
                tab_away = match["penalties"].get("away", 0)

                if tab_home > tab_away:
                    c1 = "#1ff31f"
                    c2 = "#df1515ff"
                else:
                    c1 = "#df1515ff"
                    c2 = "#1ff31f"

            else:

                if b1 > b2:
                    c1 = "#1ff31f"
                    c2 = "#df1515ff"
                else:
                    c1 = "#df1515ff"
                    c2 = "#1ff31f"

            ax.text(
                0.03,
                y,
                equipe1,
                fontsize=12,
                va="center",
                bbox=dict(facecolor=c1, edgecolor="black", boxstyle="round,pad=0.35")
            )

# Affichage du score

            if match["duree"] == "PENALTY_SHOOTOUT":

                tab_home = match["penalties"].get("home", 0)
                tab_away = match["penalties"].get("away", 0)

                texte_score = f"{b1} - {b2} ({tab_home} - {tab_away})"

            else:

                texte_score = f"{b1} - {b2}"

            ax.text(
                0.50,
                y,
                texte_score,
                fontsize=13,
                fontweight="bold",
                ha="center",
                va="center"
            )

            ax.text(
                0.97,
                y,
                equipe2,
                fontsize=12,
                ha="right",
                va="center",
                bbox=dict(facecolor=c2, edgecolor="black", boxstyle="round,pad=0.35")
            )

        else:

            gris = "#ededed"

            ax.text(
                0.03,
                y,
                equipe1,
                fontsize=12,
                va="center",
                bbox=dict(facecolor=gris, edgecolor="black", boxstyle="round,pad=0.35")
            )

            ax.text(
                0.50,
                y,
                "PRÉVU",
                fontsize=12,
                color="gray",
                ha="center",
                va="center",
                fontweight="bold"
            )

            ax.text(
                0.97,
                y,
                equipe2,
                fontsize=12,
                ha="right",
                va="center",
                bbox=dict(facecolor=gris, edgecolor="black", boxstyle="round,pad=0.35")
            )

    plt.tight_layout()

    plt.savefig(
        f"../figures/{nom_fichier}.png",
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.show()