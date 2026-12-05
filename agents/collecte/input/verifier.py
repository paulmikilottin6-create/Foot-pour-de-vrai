#!/usr/bin/env python3
"""Contrôle qualité des données avant écriture dans le Google Sheets (ou avant publication du site).

Usage : python3 agents/collecte/input/verifier.py donnees.json [trous.json]

donnees.json a le même format que pour agents/site/input/generer.py :
{"maj": "...", "Scores": [[en-têtes...], [ligne...], ...], "Classements": [...], ...}

Le script affiche un rapport lisible et écrit trous.json : la liste des trous à combler,
un par élément, avec sa priorité :
  - bloquant  : à corriger avant d'écrire (donnée fausse, format cassé, info obligatoire absente) ;
  - important : à chercher avec l'échelle de recherche (info attendue mais manquante) ;
  - mineur    : à corriger si c'est rapide (homogénéité, présentation).
Il ne modifie jamais les données.
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path

COMPS = ["L1", "PL", "LIGA", "SA", "BL", "LDC"]
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
HEURE = re.compile(r"^\d{2}:\d{2}$")
ENTIER = re.compile(r"^\d+$")
trous = []


def trou(priorite, onglet, comp, quoi, detail="", cible=None):
    trous.append({"priorite": priorite, "onglet": onglet, "competition": comp,
                  "quoi": quoi, "detail": detail, "cible": cible or {}})


def lignes(valeurs):
    if not valeurs:
        return []
    h = [str(x).strip() for x in valeurs[0]]
    out = []
    for v in valeurs[1:]:
        if not any(str(x).strip() for x in v):
            continue
        v = [("" if x is None else str(x).strip()) for x in v] + [""] * (len(h) - len(v))
        out.append(dict(zip(h, v)))
    return out


def nom_match(r):
    return f"{r.get('domicile')} - {r.get('exterieur')} ({r.get('competition')} J{r.get('journee') or '?'})"


def verifier_scores(rows):
    par_comp = defaultdict(list)
    for r in rows:
        par_comp[r["competition"]].append(r)
    vus = set()
    for c in COMPS:
        ms = par_comp.get(c, [])
        if not ms:
            trou("important", "Scores", c, "aucun match", "la compétition n'a aucune ligne dans Scores")
            continue
        nums = sorted({int(m["journee"]) for m in ms if ENTIER.match(m.get("journee", ""))})
        recente = nums[-1] if nums else None
        if c != "LDC" and len(nums) < 3:
            trou("important", "Scores", c, "moins de 3 journées", f"journées présentes : {nums or 'aucune'}")
        for m in ms:
            cle = (c, m.get("journee"), m.get("domicile"))
            if cle in vus:
                trou("bloquant", "Scores", c, "doublon", nom_match(m))
            vus.add(cle)
            if not m.get("journee"):
                trou("bloquant", "Scores", c, "journée manquante", nom_match(m), {"match": nom_match(m)})
            if not DATE.match(m.get("date", "")):
                trou("bloquant", "Scores", c, "date au mauvais format", f"{nom_match(m)} : « {m.get('date')} »")
            st = m.get("statut", "")
            if st == "termine":
                d, e = m.get("score_dom", ""), m.get("score_ext", "")
                if not (ENTIER.match(d) and ENTIER.match(e)):
                    trou("bloquant", "Scores", c, "score manquant ou mal formé", f"{nom_match(m)} : « {d} - {e} »", {"match": nom_match(m)})
                    continue
                buts = int(d) + int(e)
                b = m.get("buteurs", "")
                if buts > 0 and not b:
                    prio = "important" if (recente is None or m.get("journee") == str(recente)) else "mineur"
                    trou(prio, "Scores", c, "buteurs manquants", nom_match(m), {"match": nom_match(m), "date": m.get("date")})
                elif b:
                    if (b.lstrip().startswith("/") and int(d) > 0) or (b.rstrip().endswith("/") and int(e) > 0) or "  " in b:
                        trou("mineur", "Scores", c, "format des buteurs", f"{nom_match(m)} : « {b} »")
                    if int(d) > 0 and int(e) > 0 and " / " not in b:
                        trou("mineur", "Scores", c, "séparateur domicile / extérieur absent", f"{nom_match(m)} : « {b} »")
            elif st == "a_venir":
                if not HEURE.match(m.get("heure_paris", "")):
                    trou("bloquant", "Scores", c, "heure manquante pour un match à venir", nom_match(m), {"match": nom_match(m), "date": m.get("date")})
            elif st not in ("reporte", "annule"):
                trou("bloquant", "Scores", c, "statut inconnu", f"{nom_match(m)} : « {st} »")


def verifier_classements(rows):
    par_comp = defaultdict(list)
    for r in rows:
        par_comp[r["competition"]].append(r)
    for c in COMPS:
        rs = par_comp.get(c, [])
        if not rs:
            trou("important", "Classements", c, "classement absent")
            continue
        rangs = sorted(int(r["rang"]) for r in rs if ENTIER.match(r.get("rang", "")))
        if rangs != list(range(1, len(rs) + 1)):
            trou("bloquant", "Classements", c, "rangs incohérents", f"rangs lus : {rangs[:5]}…")
        manque_bp = [r["equipe"] for r in rs if not (r.get("bp") and r.get("bc"))]
        if manque_bp:
            trou("important", "Classements", c, "bp/bc manquants", f"{len(manque_bp)} équipes (ex. {', '.join(manque_bp[:3])})")
        manque_forme = [r["equipe"] for r in rs if not re.match(r"^[VND]{1,5}$", r.get("forme_5", ""))]
        if manque_forme and c != "LDC":
            trou("important", "Classements", c, "forme manquante ou mal formée", f"{len(manque_forme)} équipes (ex. {', '.join(manque_forme[:3])})")
        for r in rs:
            try:
                g, n, p, j, pts = (int(r[k]) for k in ("gagnes", "nuls", "perdus", "joues", "points"))
            except (ValueError, KeyError):
                trou("bloquant", "Classements", c, "valeurs non numériques", r.get("equipe", "?"))
                continue
            if g + n + p != j:
                trou("bloquant", "Classements", c, "G+N+P différent de J", r["equipe"])
            if 3 * g + n != pts:
                trou("important", "Classements", c, "points différents de 3G+N (pénalité ?)", r["equipe"])
            if r.get("bp") and r.get("bc") and r.get("diff"):
                try:
                    if int(r["bp"]) - int(r["bc"]) != int(r["diff"]):
                        trou("bloquant", "Classements", c, "diff différent de BP-BC", r["equipe"])
                except ValueError:
                    trou("bloquant", "Classements", c, "bp/bc/diff non numériques", r["equipe"])


def verifier_buteurs(rows):
    par_comp = defaultdict(list)
    for r in rows:
        par_comp[r["competition"]].append(r)
    for c in COMPS:
        bs = par_comp.get(c, [])
        if len(bs) < 10:
            trou("important", "Buteurs", c, "moins de 10 buteurs", f"{len(bs)} lignes")
        for b in bs:
            if not b.get("equipe") or not ENTIER.match(b.get("buts", "")):
                trou("important", "Buteurs", c, "club ou nombre de buts manquant", b.get("joueur", "?"))
        avec_passes = [b for b in bs if b.get("passes")]
        if bs and 0 < len(avec_passes) < len(bs):
            trou("mineur", "Buteurs", c, "colonne passes incomplète", f"{len(bs) - len(avec_passes)} joueurs sans passes sur {len(bs)}")
        avec_matchs = [b for b in bs if b.get("matchs")]
        if bs and 0 < len(avec_matchs) < len(bs):
            trou("mineur", "Buteurs", c, "colonne matchs incomplète", f"{len(bs) - len(avec_matchs)} joueurs sans matchs sur {len(bs)}")


def verifier_passeurs(rows):
    par_comp = defaultdict(list)
    for r in rows:
        par_comp[r["competition"]].append(r)
    for c in COMPS:
        ps = par_comp.get(c, [])
        if len(ps) < 10:
            trou("important", "Passeurs", c, "moins de 10 passeurs", f"{len(ps)} lignes")
        for p in ps:
            if not p.get("equipe") or not ENTIER.match(p.get("passes", "")):
                trou("important", "Passeurs", c, "club ou nombre de passes manquant", p.get("joueur", "?"))
        valeurs = [int(p["passes"]) for p in sorted(ps, key=lambda p: int(p["rang"]) if ENTIER.match(p.get("rang", "")) else 99) if ENTIER.match(p.get("passes", ""))]
        if valeurs != sorted(valeurs, reverse=True):
            trou("bloquant", "Passeurs", c, "classement pas trié par passes décroissantes")
        avec_matchs = [p for p in ps if p.get("matchs")]
        if ps and 0 < len(avec_matchs) < len(ps):
            trou("mineur", "Passeurs", c, "colonne matchs incomplète", f"{len(ps) - len(avec_matchs)} joueurs sans matchs sur {len(ps)}")


def verifier_calendrier(rows):
    par_comp = defaultdict(list)
    for r in rows:
        par_comp[r["competition"]].append(r)
    for c in COMPS:
        ms = par_comp.get(c, [])
        if not ms:
            trou("important", "Calendrier", c, "aucun match à venir", "vérifier s'il y a une trêve ; sinon chercher la prochaine journée")
        for m in ms:
            if not DATE.match(m.get("date", "")) or not HEURE.match(m.get("heure_paris", "")):
                trou("bloquant", "Calendrier", c, "date ou heure manquante", f"{m.get('domicile')} - {m.get('exterieur')}")
            if not m.get("journee"):
                trou("bloquant", "Calendrier", c, "journée manquante", f"{m.get('domicile')} - {m.get('exterieur')}")


def verifier_stats(rows):
    par_comp = defaultdict(list)
    for r in rows:
        par_comp[r["competition"]].append(r)
    for c in COMPS:
        st = par_comp.get(c, [])
        if len(st) < 4:
            trou("important", "Statistiques", c, "moins de 4 statistiques", f"{len(st)} lignes")
        noms = " ".join(s.get("indicateur", "").lower() for s in st)
        if c != "LDC":
            for attendu in ("attaque", "défense"):
                if attendu not in noms:
                    trou("important", "Statistiques", c, f"statistique « meilleure {attendu} » absente")
        for s in st:
            v = s.get("valeur", "")
            if not v:
                trou("important", "Statistiques", c, "valeur vide", s.get("indicateur", "?"))
            elif re.match(r"^-?0\d", v):
                trou("bloquant", "Statistiques", c, "zéro en tête", f"{s.get('indicateur')} : « {v} » (écrire par exemple 3.07)")
            elif re.match(r"^-?\d+,\d+$", v):
                trou("mineur", "Statistiques", c, "virgule décimale", f"{s.get('indicateur')} : « {v} » (écrire avec un point, le site affiche la virgule)")


def verifier_articles(rows):
    grands = [a for a in rows if a.get("type") == "grand"]
    syn = [a for a in rows if a.get("type") == "synthese"]
    if len(grands) != 1:
        trou("bloquant", "Articles", "", "il faut exactement 1 grand article", f"{len(grands)} trouvé(s)")
    if len(syn) != 2:
        trou("bloquant", "Articles", "", "il faut exactement 2 synthèses", f"{len(syn)} trouvée(s)")
    for a in grands:
        n = len(a.get("texte", "").split())
        if not 400 <= n <= 600:
            trou("bloquant", "Articles", a.get("competition", ""), "longueur du grand article hors limites", f"{n} mots (400 à 600 attendus)")
        if "## " not in a.get("texte", ""):
            trou("important", "Articles", a.get("competition", ""), "grand article sans intertitre")
        if not a.get("chapeau"):
            trou("important", "Articles", a.get("competition", ""), "grand article sans chapeau")
    for a in syn:
        n = len(a.get("texte", "").split())
        if n > 90:
            trou("important", "Articles", a.get("competition", ""), "synthèse trop longue", f"« {a.get('titre')} » : {n} mots (2 à 3 lignes attendues)")
    for a in rows:
        if not a.get("sources"):
            trou("bloquant", "Articles", a.get("competition", ""), "article sans source", a.get("titre", "?"))
        if a.get("competition") not in COMPS:
            trou("bloquant", "Articles", a.get("competition", ""), "code de compétition inconnu", a.get("titre", "?"))


def main(src, dst="trous.json"):
    brut = json.loads(Path(src).read_text(encoding="utf-8"))
    verifier_scores(lignes(brut.get("Scores")))
    verifier_classements(lignes(brut.get("Classements")))
    verifier_buteurs(lignes(brut.get("Buteurs")))
    verifier_passeurs(lignes(brut.get("Passeurs")))
    verifier_calendrier(lignes(brut.get("Calendrier")))
    verifier_stats(lignes(brut.get("Statistiques")))
    verifier_articles(lignes(brut.get("Articles")))

    ordre = {"bloquant": 0, "important": 1, "mineur": 2}
    trous.sort(key=lambda t: (ordre[t["priorite"]], t["onglet"], t["competition"]))
    Path(dst).write_text(json.dumps(trous, ensure_ascii=False, indent=1), encoding="utf-8")
    compte = {p: sum(1 for t in trous if t["priorite"] == p) for p in ("bloquant", "important", "mineur")}
    print(f"CONTRÔLE QUALITÉ : {compte['bloquant']} bloquant(s), {compte['important']} important(s), {compte['mineur']} mineur(s) — détail dans {dst}")
    groupes = defaultdict(list)
    for t in trous:
        groupes[(t["priorite"], t["onglet"], t["competition"], t["quoi"])].append(t["detail"])
    for prio in ("bloquant", "important", "mineur"):
        for (p, onglet, comp, quoi), details in sorted(groupes.items()):
            if p != prio:
                continue
            ex = "; ".join(d for d in details[:3] if d)
            plus = f" (+{len(details) - 3})" if len(details) > 3 else ""
            print(f"- [{p}] {onglet} {comp} : {quoi} ×{len(details)}" + (f" — {ex}{plus}" if ex else ""))
    if not trous:
        print("Aucun trou : les données sont complètes.")


if __name__ == "__main__":
    main(*sys.argv[1:3])
