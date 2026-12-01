# variables perso

#exemple : différence de buts de chaque équipe 

import pandas as pd


def calculer_difference_buts(df):

    domicile = pd.DataFrame({
        "equipe": df["equipe_domicile"],
        "difference": df["buts_domicile"] - df["buts_exterieur"]
    })

    exterieur = pd.DataFrame({
        "equipe": df["equipe_exterieure"],
        "difference": df["buts_exterieur"] - df["buts_domicile"]
    })

    differences = pd.concat([domicile, exterieur])

    differences = (
        differences
        .groupby("equipe", as_index=False)["difference"]
        .sum()
        .sort_values("difference", ascending=False)
    )

    return differences