import pandas as pd
from src.chargement_donnees_matchs import (
    recuperer_matchs_complets,
    sauvegarder_json,
    transformer_en_dataframe
)


def preparer_donnees(token):

    # Récupération des données
    matches = recuperer_matchs_complets(
        token,
        "2026-06-11",
        "2026-07-20"
    )

    # Sauvegarde du JSON brut
    sauvegarder_json(matches, "../donnees/brutes/matchs.json")

    # Transformation en DataFrame
    df = transformer_en_dataframe(matches)

    # Suppression des doublons
    df = df.drop_duplicates(subset="id")

    # Suppression de la colonne id
    df = df.drop(columns=["id"])

    # Format des dates
    df["date"] = pd.to_datetime(df["date"])
    df["date"] = df["date"].dt.strftime("%d/%m/%Y - %H:%M")

# 
# Correction des scores en cas de tirs au but
    mask = df["duree"] == "PENALTY_SHOOTOUT"

    df.loc[mask, "buts_domicile"] = (
        df.loc[mask, "buts_domicile"]
        - df.loc[mask, "penalties"].apply(lambda x: x.get("home", 0))
    )

    df.loc[mask, "buts_exterieur"] = (
        df.loc[mask, "buts_exterieur"]
        - df.loc[mask, "penalties"].apply(lambda x: x.get("away", 0))
    )

    # Vainqueur
    df["vainqueur"] = df.apply(
        lambda row: (
            "Nul"
            if row["buts_domicile"] == row["buts_exterieur"]
            else (
                row["equipe_domicile"]
                if row["buts_domicile"] > row["buts_exterieur"]
                else row["equipe_exterieure"]
            )
        ),
        axis=1
    )

    # Traduction des phases
    phase_map = {
        "GROUP_STAGE": "POULES",
        "LAST_32": "1/16",
        "LAST_16": "1/8",
        "QUARTER_FINALS": "1/4",
        "SEMI_FINALS": "1/2",
        "THIRD_PLACE": "TROISIEME_PLACE"
    }

    df["phase"] = df["phase"].replace(phase_map)

    # Groupes
    df["groupe"] = df["groupe"].str.replace("GROUP_", "", regex=False)
    
    # Bosnie et Cape vert
    df["equipe_domicile"] = df["equipe_domicile"].str.replace({
        "Bosnia-Herzegovina" : "Bosnia",
        "Cape Verde Islands" : "Cape Verde"                                                             
    })
    df["equipe_exterieure"] = df["equipe_exterieure"].str.replace({
        "Bosnia-Herzegovina" : "Bosnia",
        "Cape Verde Islands" : "Cape Verde"                                                             
    })


    # Statuts
    df["statut"] = df["statut"].replace({
        "FINISHED": "TERMINE",
        "TIMED": "PREVU"
    })

    # Buts en entiers
    df["buts_domicile"] = df["buts_domicile"].fillna(0).astype(int)
    df["buts_exterieur"] = df["buts_exterieur"].fillna(0).astype(int)

    # Sauvegarde du CSV
    df.to_csv("../donnees/brutes/matchs.csv", index=False)

    return df


