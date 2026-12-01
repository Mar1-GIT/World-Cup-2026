import pandas as pd


def calculer_classement_groupes(df):

    # On ne garde que les matchs terminés
    matchs = df[df["statut"] == "TERMINE"].copy()

    lignes = []

    for _, match in matchs.iterrows():

        equipe_dom = match["equipe_domicile"]
        equipe_ext = match["equipe_exterieure"]

        buts_dom = match["buts_domicile"]
        buts_ext = match["buts_exterieur"]

        groupe = match["groupe"]

        # Attribution des points
        if buts_dom > buts_ext:
            points_dom = 3
            points_ext = 0

        elif buts_dom < buts_ext:
            points_dom = 0
            points_ext = 3

        else:
            points_dom = 1
            points_ext = 1

        # Ligne équipe domicile
        lignes.append({
            "groupe": groupe,
            "equipe": equipe_dom,
            "points": points_dom,
            "buts_pour": buts_dom,
            "buts_contre": buts_ext,
            "matchs": 1
        })

        # Ligne équipe extérieure
        lignes.append({
            "groupe": groupe,
            "equipe": equipe_ext,
            "points": points_ext,
            "buts_pour": buts_ext,
            "buts_contre": buts_dom,
            "matchs": 1
        })

    classement = pd.DataFrame(lignes)

    classement = (
        classement
        .groupby(["groupe", "equipe"], as_index=False)
        .sum()
    )

    # Différence de buts
    classement["difference_buts"] = (
        classement["buts_pour"]
        - classement["buts_contre"]
    )

    # Tri comme dans les compétitions officielles
    classement = classement.sort_values(
        by=["groupe", "points", "difference_buts", "buts_pour"],
        ascending=[True, False, False, False]
    )
    classement = classement[
    [
        "groupe",
        "equipe",
        "matchs",
        "buts_pour",
        "buts_contre",
        "difference_buts",
        "points"
    ]
]

    return classement