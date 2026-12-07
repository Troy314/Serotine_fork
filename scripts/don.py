#!/usr/bin/env python3
"""Écrit dans data/don.json le total des dons de l'année (formulaire HelloAsso Sérotine).

Seul le total est enregistré, aucune donnée sur les donateurs.
Variables d'environnement : HELLOASSO_CLIENT_ID, HELLOASSO_CLIENT_SECRET.
"""
import json
import os
import urllib.parse
import urllib.request
from datetime import date

API = "https://api.helloasso.com"
FORM = "/v5/organizations/auroralpes/forms/Donation/3/payments"
OBJECTIF = 200  # euros par année civile
SORTIE = os.path.join(os.path.dirname(__file__), "..", "data", "don.json")


def appel(url, data=None, token=None):
    headers = {"User-Agent": "serotine.fr", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = urllib.parse.urlencode(data).encode() if data else None
    with urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=30) as r:
        return json.load(r)


def total_annee(token, annee):
    centimes, suite = 0, None
    while True:
        params = {"from": f"{annee}-01-01", "states": "Authorized", "pageSize": 100}
        if suite:
            params["continuationToken"] = suite
        page = appel(f"{API}{FORM}?{urllib.parse.urlencode(params)}", token=token)
        if not page["data"]:
            return centimes / 100
        # amountTip : contribution facultative à HelloAsso, qui ne revient pas à l'association
        centimes += sum(p["amount"] - p.get("amountTip", 0) for p in page["data"])
        nouveau = page.get("pagination", {}).get("continuationToken")
        if not nouveau or nouveau == suite:
            return centimes / 100
        suite = nouveau


def main():
    token = appel(f"{API}/oauth2/token", data={
        "grant_type": "client_credentials",
        "client_id": os.environ["HELLOASSO_CLIENT_ID"],
        "client_secret": os.environ["HELLOASSO_CLIENT_SECRET"],
    })["access_token"]
    annee = date.today().year
    don = {"annee": annee, "montant": round(total_annee(token, annee)), "objectif": OBJECTIF}
    with open(SORTIE, "w", encoding="utf-8") as f:
        f.write(json.dumps(don) + "\n")
    print(don)


if __name__ == "__main__":
    main()
