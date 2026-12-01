import requests
import pandas as pd
import json
import os
from datetime import datetime, timedelta

# URL de base de l'API football-data
BASE_URL = "https://api.football-data.org/v4"


def recuperer_matchs(token, date_from=None, date_to=None):
    # Récupère les matchs depuis l'API

    url = f"{BASE_URL}/matches"

    # Paramètres de filtre (optionnels)
    params = {}

    # Date de début de récupération
    if date_from:
        params["dateFrom"] = date_from

    # Date de fin de récupération
    if date_to:
        params["dateTo"] = date_to

    # Authentification API
    headers = {
        "X-Auth-Token": token
    }

    # Appel à l'API
    response = requests.get(url, headers=headers, params=params)

    # Vérifie que la requête a réussi
    if response.status_code != 200:
        raise Exception(f"Erreur API : {response.status_code} - {response.text}")

    # Conversion du JSON en dictionnaire Python
    data = response.json()

    # On garde uniquement la liste des matchs de coupe du monde
    matches = data["matches"]

    # FILTRE de compétition
    matches = [
        m for m in matches
        if m.get("competition", {}).get("name") == "FIFA World Cup"
    ]

    return matches




def recuperer_matchs_complets(token, date_debut, date_fin):

    tous_les_matchs = []
    debut = datetime.strptime(date_debut, "%Y-%m-%d")
    fin = datetime.strptime(date_fin, "%Y-%m-%d")

    while debut <= fin:
        fin_chunk = min(debut + timedelta(days=9), fin)

        matches = recuperer_matchs(
            token,
            debut.strftime("%Y-%m-%d"),
            (fin_chunk + timedelta(days=1)).strftime("%Y-%m-%d")  
        )

        tous_les_matchs.extend(matches)
        debut = fin_chunk + timedelta(days=1)

    return tous_les_matchs
    return tous_les_matchs

def sauvegarder_json(matches, chemin_fichier):
    # Sauvegarde les données brutes de l'API en fichier JSON local

    # Crée le dossier si nécessaire
    os.makedirs(os.path.dirname(chemin_fichier), exist_ok=True)

    # Écriture du fichier JSON
    with open(chemin_fichier, "w", encoding="utf-8") as f:
        json.dump(matches, f, ensure_ascii=False, indent=4)


def charger_json(chemin_fichier):
    # Charge les données JSON locales sans appeler l'API

    with open(chemin_fichier, "r", encoding="utf-8") as f:
        return json.load(f)


def transformer_en_dataframe(matches):
    # Transforme les données JSON en DataFrame

    lignes = []

    for match in matches:

        # Score du match 
        score = match.get("score", {})
        full_time = score.get("fullTime", {})

        lignes.append({

            # Identifiant unique du match
            "id": match.get("id"),

            # Date et heure du match
            "date": match.get("utcDate"),

            # Phase du tournoi (groupes, élimination...)
            "phase": match.get("stage"),

            # Groupe du match (si applicable)
            "groupe": match.get("group"),

            # Nom équipe domicile
            "equipe_domicile": match.get("homeTeam", {}).get("name"),

            # Nom équipe extérieure
            "equipe_exterieure": match.get("awayTeam", {}).get("name"),

            # Buts équipe domicile
            "buts_domicile": full_time.get("home"),

            # Buts équipe extérieure
            "buts_exterieur": full_time.get("away"),
            # Équipe gagnante
            "vainqueur": score.get("winner"),

            # Statut du match (terminé, programmé...)
            "statut": match.get("status"),

            "duree" : score.get("duration"),

            "penalties" : score.get("penalties", {}),

        })

    # Conversion en DataFrame pandas
    return pd.DataFrame(lignes)