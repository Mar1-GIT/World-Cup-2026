import requests
import pandas as pd
import os

BASE_URL = "https://api.football-data.org/v4"


def recuperer_buteurs(token, competition_id=2000):
    """
    Récupère TOUS les buteurs de la compétition
    """

    url = f"{BASE_URL}/competitions/{competition_id}/scorers"
    headers = {"X-Auth-Token": token}
    params = {"limit": 10000}  # Force à récupérer tous les résultats

    response = requests.get(url, headers=headers, params=params)

    if response.status_code != 200:
        raise Exception(f"Erreur API : {response.status_code} - {response.text}")

    return response.json()["scorers"]


def transformer_buteurs_en_dataframe(buteurs):
    """
    Transforme la liste des buteurs en DataFrame propre
    """

    lignes = []

    for b in buteurs:
        lignes.append({
            "joueur": b["player"]["name"],
            "equipe": b["team"]["name"],
            "buts": b["goals"],
            "penalties": b.get("penalties", 0)
        })

    return pd.DataFrame(lignes)


def sauvegarder_csv(df, chemin):
    """
    Sauvegarde le DataFrame en CSV local
    """

    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    df.to_csv(chemin, index=False)
    print(f"✓ Fichier sauvegardé : {chemin}")


# Exemple d'utilisation
if __name__ == "__main__":
    TOKEN = os.getenv("FOOTBALL_DATA_API_KEY")
    
    buteurs = recuperer_buteurs(TOKEN)
    print(f"Total buteurs récupérés : {len(buteurs)}")
    
    df = transformer_buteurs_en_dataframe(buteurs)
    print(f"Total buts : {df['buts'].sum()}")
    
    sauvegarder_csv(df, "data/buteurs_wc2026.csv")