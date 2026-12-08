#!/usr/bin/env python3
"""Génère docs/index.html à partir des données du Google Sheets.

Usage : python3 agents/site/input/generer.py donnees.json docs/index.html [--paris-seulement]
(--paris-seulement : site réduit à l'onglet « Paris de la semaine » et à son historique)

donnees.json contient la valeur `maj` (date et heure de la collecte, lue dans Sources!D2)
et, pour chaque onglet, les valeurs brutes lues avec le connecteur Google Sheets,
en-têtes compris (ligne 1) :
{
  "maj": "2026-12-04 19:30",
  "Scores": [["competition", "journee", ...], ["L1", "", ...], ...],
  "Classements": [...], "Buteurs": [...], "Passeurs": [...], "Calendrier": [...],
  "Paris": [...], "Historique_paris": [...],
  "Statistiques": [...], "Articles": [...]
}
L'onglet Sources n'est jamais lu ni affiché.
"""
import json, re, sys
from pathlib import Path

ONGLETS = {"Scores": "scores", "Classements": "classements", "Buteurs": "buteurs", "Passeurs": "passeurs",
           "Paris": "paris", "Historique_paris": "historique", "Calendrier": "calendrier", "Statistiques": "statistiques", "Articles": "articles"}
TEMPLATE = Path(__file__).with_name("template.html")
MOTS_INTERDITS = re.compile(r"source inaccessible|paywall|données indisponibles|donnée manquante", re.I)


def lignes(valeurs):
    if not valeurs:
        return []
    entetes = [str(h).strip() for h in valeurs[0]]
    out = []
    for v in valeurs[1:]:
        if not any(str(x).strip() for x in v):
            continue
        v = list(v) + [""] * (len(entetes) - len(v))
        out.append({h: ("" if x is None else x) for h, x in zip(entetes, v)})
    return out


def main(src, dst, *options):
    paris_seulement = "--paris-seulement" in options
    brut = json.loads(Path(src).read_text(encoding="utf-8"))
    data = {"maj": brut.get("maj", "")}
    for onglet, cle in ONGLETS.items():
        data[cle] = lignes(brut.get(onglet, []))

    # Contrôles avant publication
    problemes = []
    if paris_seulement:
        # Site réduit aux paris : seuls les onglets Paris et Historique_paris sont affichés
        data["mode"] = "paris"
        if not data["paris"]:
            problemes.append("aucun pari dans l'onglet Paris")
    else:
        for cle in ONGLETS.values():
            if cle not in ("buteurs", "passeurs", "paris", "historique") and not data[cle]:
                problemes.append(f"onglet vide : {cle}")
        if not any(a.get("type") == "grand" for a in data["articles"]):
            problemes.append("aucun grand article")
    for a in data["articles"]:
        if MOTS_INTERDITS.search(" ".join(str(a.get(k, "")) for k in ("titre", "chapeau", "texte"))):
            problemes.append(f"mot interdit dans l'article : {a.get('titre')}")
    for p in data["paris"]:
        if MOTS_INTERDITS.search(str(p.get("analyse", ""))):
            problemes.append(f"mot interdit dans l'analyse du pari : {p.get('pari')}")

    html = TEMPLATE.read_text(encoding="utf-8")
    bloc = "const DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";"
    html, n = re.subn(r"const DATA = \{.*?\};", lambda m: bloc, html, count=1, flags=re.S)
    if n != 1:
        problemes.append("bloc DATA introuvable dans le gabarit")
    if len(html.encode("utf-8")) > 1_000_000:
        problemes.append("fichier de plus de 1 Mo")

    if problemes:
        print("PUBLICATION ANNULÉE :", *problemes, sep="\n- ")
        sys.exit(1)
    Path(dst).parent.mkdir(parents=True, exist_ok=True)
    Path(dst).write_text(html, encoding="utf-8")
    print(f"OK : {dst} ({len(html.encode('utf-8'))//1024} Ko) — " +
          ", ".join(f"{k} {len(v)}" for k, v in data.items() if k != "maj"))


if __name__ == "__main__":
    main(*sys.argv[1:])
