#!/usr/bin/env python3
"""Calcul des probabilités, de la value et de la mise conseillée pour l'agent Paris.

Deux commandes :

  python3 agents/paris/input/calcul.py evaluer donnees.json candidats.json paris.json
      Évalue chaque pari candidat, vérifie la sélection (vendredi : au moins 6 safe, 3 fun, 1 hyperfun ; lundi : sans minimum)
      et écrit paris.json : "paris" (le détail), "lignes" (en-têtes + lignes, dans l'ordre exact
      des colonnes de l'onglet Paris, prêtes à écrire) et "alertes".

  python3 agents/paris/input/calcul.py bilan donnees.json paris_precedents.json bilan.json
      Propose le résultat (gagne / perdu / ?) des paris du passage précédent,
      à partir des scores et des buteurs de l'onglet Scores, et le résultat réel (score, buteurs).

  python3 agents/paris/input/calcul.py calibration donnees.json
      Tableau d'apprentissage à partir de Historique_paris : taux de réussite réel contre
      probabilité annoncée, rendement et score de Brier, par catégorie, sport, type de pari,
      compétition et bookmaker.

donnees.json : les onglets du Sheet, au format de agents/site/input/generer.py
(au minimum Classements, Buteurs, Passeurs et Scores, en-têtes compris).

candidats.json : une liste de paris candidats. Champs :
  categorie      safe | fun | hyperfun
  type           resultat | buteur | passeur | combine | mma
  competition    L1, PL, LIGA, SA, BL, LDC, ou MMA pour un combat
  domicile, exterieur, date (AAAA-MM-JJ), heure (HH:MM, heure de Paris)
                 pour un combat : domicile = combattant 1, exterieur = combattant 2
  evenement      (mma) le nom de la soirée, par exemple « UFC 330 » ou « ARES 35 »
  selection      resultat : 1, N, 2, 1N, N2, 12, +1.5, +2.5, -2.5, -3.5, BTTS_oui, BTTS_non
                 buteur / passeur : le nom du joueur, tel qu'il est écrit dans Buteurs ou Passeurs
                 mma : 1, 2 (vainqueur), 1_KO, 2_KO, 1_SOUMISSION, 2_SOUMISSION, 1_DECISION,
                       2_DECISION, DISTANCE_OUI, DISTANCE_NON
  cote           cote décimale relevée (par exemple 1.85)
  bookmaker      Winamax, Betclic, ou un autre bookmaker agréé en France
  cotes_marche   (facultatif) les cotes 1/N/2 du même bookmaker (ou 1/2 pour un vainqueur MMA),
                 pour retirer sa marge exactement
  proba_manuelle (facultatif) probabilité en % si le modèle ne peut rien calculer (joueur absent des tops 10) ;
                 OBLIGATOIRE pour un combat de MMA (le modèle ne couvre que le foot), avec justification
  ajustement     (facultatif) correction en points de %, entre -10 et +10 (blessure, rotation, enjeu)
  justification  (obligatoire si ajustement ou proba_manuelle)
  analyse        2 lignes en français pour le site
  sources        liens séparés par " | " (la page où la cote a été lue en premier)
  selections     (type combine) liste de sélections au même format (sans cote), cote = cote du combiné

La probabilité de l'agent mélange le modèle (50 %) et le marché sans sa marge (50 %),
pour éviter les excès d'un modèle simple. Le modèle reste volontairement simple et transparent : loi de Poisson sur les buts
marqués et encaissés par match (classement), avantage du terrain, et cadence de buts
ou de passes par match pour les joueurs. L'agent peut l'ajuster, dans une limite fixe.
"""
import json, math, re, sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from pathlib import Path

POIDS_MODELE = 0.5   # probabilité agent = 50 % modèle + 50 % marché (sans marge), avant ajustement
ECART_SEUIL = 10     # au-delà de 10 points d'écart modèle/marché, le poids du modèle diminue (le modèle se trompe plus souvent que le marché)
ECART_MAX = 8        # la proba finale de l'agent ne s'écarte jamais de plus de 8 points de celle du bookmaker
# Cadence de référence vers laquelle on ramène les joueurs (les tops 10 surperforment souvent sur un petit échantillon)
CADENCE_REF = {"buts": 0.30, "passes": 0.20}
MARGE_DEFAUT = {"resultat": 0.06, "buteur": 0.12, "passeur": 0.15, "combine": 0.12, "mma": 0.05}
MMA_OBJECTIF = 5     # objectif : 5 paris MMA par passage quand il y a des combats (pas un maximum)
CATEGORIES = {
    #            cote min, cote max, proba agent min, mise max (% du budget), risque
    "safe":     (1.20, 2.10, 55.0, 3.0, "faible"),
    "fun":      (2.00, 5.50, 20.0, 1.5, "moyen"),
    "hyperfun": (5.50, 60.0, 2.0, 0.5, "élevé"),
}
QUOTA = {"safe": 6, "fun": 3, "hyperfun": 1}   # MINIMUMS du passage du vendredi (pas de maximum)
# Colonnes des onglets Paris et Historique_paris (ligne 1 du Sheet), dans cet ordre
COLONNES = ["id", "passage", "categorie", "sport", "competition", "evenement", "match", "date", "heure_paris",
            "type", "pari", "cote", "bookmaker", "proba_book", "proba_agent", "value", "risque", "mise_pct",
            "analyse", "sources", "statut", "resultat_reel"]
LIVRES_PREFERES = ("winamax", "betclic")
LIVRES_FR = ("winamax", "betclic", "unibet", "parions sport", "pmu", "zebet", "netbet", "bwin",
             "vbet", "olybet", "genybet", "feeling bet", "betsson", "partouche", "barrière", "ps3838")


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


def nombre(x, defaut=None):
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return defaut


def norm(s):
    s = str(s or "").lower()
    for a, b in (("é", "e"), ("è", "e"), ("ê", "e"), ("ë", "e"), ("à", "a"), ("â", "a"), ("ä", "a"), ("á", "a"),
                 ("í", "i"), ("ï", "i"), ("î", "i"), ("ó", "o"), ("ö", "o"), ("ô", "o"), ("ø", "o"),
                 ("ú", "u"), ("ü", "u"), ("û", "u"), ("ç", "c"), ("ñ", "n"), ("ß", "ss"), ("ć", "c"), ("č", "c"), ("š", "s"), ("ž", "z")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9 ]", " ", s).split()


def meme_nom(a, b):
    """Vrai si deux noms désignent sans doute la même équipe ou le même joueur."""
    na, nb = norm(a), norm(b)
    if not na or not nb:
        return False
    if na == nb:
        return True
    ignore = {"fc", "ac", "as", "sc", "cf", "rc", "ss", "us", "og", "afc", "de", "la", "le", "real", "club", "sv", "vfb", "vfl", "tsg", "1", "04", "05", "1899"}
    sa, sb = set(na) - ignore, set(nb) - ignore
    return bool(sa and sb and (sa <= sb or sb <= sa))


class Modele:
    def __init__(self, donnees):
        self.classements = lignes(donnees.get("Classements"))
        self.joueurs = lignes(donnees.get("Buteurs")) + lignes(donnees.get("Passeurs"))
        self.scores = lignes(donnees.get("Scores"))

    def equipe(self, comp, nom):
        for r in self.classements:
            if r.get("competition") == comp and meme_nom(r.get("equipe"), nom):
                return r
        return None

    def moyenne_ligue(self, comp):
        rs = [r for r in self.classements if r.get("competition") == comp and nombre(r.get("joues"), 0) > 0 and nombre(r.get("bp")) is not None]
        if not rs:
            return 1.4
        return sum(nombre(r["bp"]) for r in rs) / sum(nombre(r["joues"]) for r in rs)

    def forces(self, comp, nom):
        r = self.equipe(comp, nom)
        moy = self.moyenne_ligue(comp)
        if not r or nombre(r.get("joues"), 0) <= 0 or nombre(r.get("bp")) is None or nombre(r.get("bc")) is None:
            return None
        j = nombre(r["joues"])
        # Lissage : on mélange avec la moyenne pour ne pas surréagir aux petits échantillons.
        poids = j / (j + 4)
        att = poids * (nombre(r["bp"]) / j) / moy + (1 - poids)
        dfn = poids * (nombre(r["bc"]) / j) / moy + (1 - poids)
        return att, dfn, moy

    def lambdas(self, comp, dom, ext):
        fd, fe = self.forces(comp, dom), self.forces(comp, ext)
        if not fd or not fe:
            return None
        moy = fd[2]
        return moy * fd[0] * fe[1] * 1.12, moy * fe[0] * fd[1] * 0.90

    @staticmethod
    def grille(ld, le, n=11):
        pd = [math.exp(-ld) * ld ** k / math.factorial(k) for k in range(n)]
        pe = [math.exp(-le) * le ** k / math.factorial(k) for k in range(n)]
        return [[pd[i] * pe[j] for j in range(n)] for i in range(n)]

    def proba_resultat(self, comp, dom, ext, sel):
        lam = self.lambdas(comp, dom, ext)
        if not lam:
            return None
        g = self.grille(*lam)
        n = len(g)
        cases = [(i, j, g[i][j]) for i in range(n) for j in range(n)]
        p = lambda f: sum(x for i, j, x in cases if f(i, j))
        table = {
            "1": lambda i, j: i > j, "N": lambda i, j: i == j, "2": lambda i, j: i < j,
            "1N": lambda i, j: i >= j, "N2": lambda i, j: i <= j, "12": lambda i, j: i != j,
            "+1.5": lambda i, j: i + j >= 2, "+2.5": lambda i, j: i + j >= 3,
            "-2.5": lambda i, j: i + j <= 2, "-3.5": lambda i, j: i + j <= 3,
            "BTTS_oui": lambda i, j: i > 0 and j > 0, "BTTS_non": lambda i, j: i == 0 or j == 0,
        }
        if sel not in table:
            return None
        return 100 * p(table[sel])

    def joueur(self, comp, nom):
        for r in self.joueurs:
            if r.get("competition") == comp and meme_nom(r.get("joueur"), nom):
                return r
        return None

    def proba_joueur(self, comp, nom, dom, ext, champ):
        r = self.joueur(comp, nom)
        if not r:
            return None
        n, m = nombre(r.get(champ)), nombre(r.get("matchs"))
        if n is None or not m:
            return None
        # Cadence lissée : on la ramène vers une cadence de référence (6 matchs « fictifs »).
        cadence = (n + 6 * CADENCE_REF[champ]) / (m + 6)
        # Le nombre de buts attendus de son équipe dans CE match, comparé à sa moyenne habituelle.
        a_dom = meme_nom(r.get("equipe"), dom)
        lam_eq = self.lambdas(comp, dom, ext)
        eq = self.equipe(comp, r.get("equipe"))
        coef = 1.0
        if lam_eq and eq and nombre(eq.get("joues"), 0) > 0 and nombre(eq.get("bp"), 0) > 0:
            moyenne_eq = nombre(eq["bp"]) / nombre(eq["joues"])
            coef = (lam_eq[0] if a_dom else lam_eq[1]) / moyenne_eq
        # 0,88 : risque de ne pas jouer tout le match (remplacement, rotation).
        lam = cadence * coef * 0.88
        return 100 * (1 - math.exp(-lam))


def proba_book(c):
    cote = nombre(c.get("cote"))
    marche = c.get("cotes_marche") or {}
    if c.get("type") == "resultat" and all(nombre(marche.get(k)) for k in ("1", "N", "2")):
        inv = {k: 1 / nombre(marche[k]) for k in ("1", "N", "2")}
        tot = sum(inv.values())
        sel = c.get("selection")
        parts = {"1": ["1"], "N": ["N"], "2": ["2"], "1N": ["1", "N"], "N2": ["N", "2"], "12": ["1", "2"]}
        if sel in parts:
            return 100 * sum(inv[k] for k in parts[sel]) / tot, "marge retirée exactement"
    # Marchés à deux issues (plus/moins, les deux équipes marquent) : si les deux cotes du même
    # bookmaker sont données dans cotes_marche, la marge est retirée exactement (ajout du 08/12).
    paires = {"+1.5": "-1.5", "-1.5": "+1.5", "+2.5": "-2.5", "-2.5": "+2.5", "+3.5": "-3.5", "-3.5": "+3.5",
              "BTTS_oui": "BTTS_non", "BTTS_non": "BTTS_oui"}
    sel = c.get("selection")
    if c.get("type") == "resultat" and sel in paires and nombre(marche.get(sel)) and nombre(marche.get(paires[sel])):
        a, b = 1 / nombre(marche[sel]), 1 / nombre(marche[paires[sel]])
        return 100 * a / (a + b), "marge retirée exactement"
    if c.get("type") == "mma" and c.get("selection") in ("1", "2") and all(nombre(marche.get(k)) for k in ("1", "2")):
        inv = {k: 1 / nombre(marche[k]) for k in ("1", "2")}
        return 100 * inv[c["selection"]] / sum(inv.values()), "marge retirée exactement"
    marge = MARGE_DEFAUT.get(c.get("type"), 0.08)
    return 100 / cote / (1 + marge), f"marge estimée à {round(marge * 100)} %"


def proba_modele(m, c):
    t = c.get("type")
    if t == "resultat":
        return m.proba_resultat(c["competition"], c["domicile"], c["exterieur"], c.get("selection"))
    if t in ("buteur", "passeur"):
        return m.proba_joueur(c["competition"], c.get("selection"), c["domicile"], c["exterieur"], "buts" if t == "buteur" else "passes")
    if t == "mma":
        return nombre(c.get("proba_manuelle"))  # estimation de l'agent, mélangée ensuite avec le marché
    if t == "combine":
        ps = []
        for s in c.get("selections") or []:
            s = {**s}
            s.setdefault("competition", c.get("competition"))
            p = proba_modele(m, s)
            if p is None:
                p = nombre(s.get("proba_manuelle"))
            if p is None:
                return None
            ps.append(p / 100)
        return 100 * math.prod(ps) if ps else None
    return None


def de(nom):
    """« de Lens », « d'Elche » : élision devant une voyelle ou un h muet (retour de l'agent Site du 05/12)."""
    n = str(nom or "")
    return ("d'" if n[:1].lower() in "aeiouyhéèêâîôûàœ" else "de ") + n


def libelle(c):
    t, s, dom, ext = c.get("type"), str(c.get("selection", "")), c.get("domicile"), c.get("exterieur")
    if t == "resultat":
        return {"1": f"Victoire {de(dom)}", "N": "Match nul", "2": f"Victoire {de(ext)}",
                "1N": f"{dom} ou nul", "N2": f"{ext} ou nul", "12": f"{dom} ou {ext} (pas de nul)",
                "+1.5": "Plus de 1,5 but", "+2.5": "Plus de 2,5 buts", "-2.5": "Moins de 2,5 buts",
                "-3.5": "Moins de 3,5 buts", "BTTS_oui": "Les deux équipes marquent",
                "BTTS_non": "Au moins une équipe ne marque pas"}.get(s, s)
    if t == "buteur":
        return f"{s} buteur"
    if t == "passeur":
        return f"{s} passeur décisif"
    if t == "mma":
        f1, f2 = dom, ext
        return {"1": f"Victoire {de(f1)}", "2": f"Victoire {de(f2)}",
                "1_KO": f"{f1} gagne par KO/TKO", "2_KO": f"{f2} gagne par KO/TKO",
                "1_SOUMISSION": f"{f1} gagne par soumission", "2_SOUMISSION": f"{f2} gagne par soumission",
                "1_DECISION": f"{f1} gagne aux points", "2_DECISION": f"{f2} gagne aux points",
                "DISTANCE_OUI": "Le combat va à la décision", "DISTANCE_NON": "Le combat ne va pas à la décision"}.get(s, c.get("libelle") or s)
    if t == "combine":
        return c.get("libelle") or "Combiné : " + " + ".join(libelle({**x, "domicile": x.get("domicile", dom), "exterieur": x.get("exterieur", ext)}) for x in c.get("selections") or [])
    return s


def evaluer(src, cand, dst):
    donnees = json.loads(Path(src).read_text(encoding="utf-8"))
    candidats = json.loads(Path(cand).read_text(encoding="utf-8"))
    m = Modele(donnees)
    maintenant = datetime.now(ZoneInfo("Europe/Paris")).replace(tzinfo=None)  # heure de Paris, quel que soit le fuseau de la machine
    passage = maintenant.strftime("%Y-%m-%d")
    # Le site publie à 0 h 15 la nuit suivante quand l'agent tourne le soir.
    publication = maintenant
    if maintenant.hour >= 18:
        publication = (maintenant + timedelta(days=1)).replace(hour=0, minute=15, second=0, microsecond=0)
    retenus, alertes = [], []

    for i, c in enumerate(candidats, 1):
        nom = f"#{i} {c.get('domicile')} - {c.get('exterieur')} : {c.get('selection') or c.get('libelle')}"
        cat, cote = c.get("categorie"), nombre(c.get("cote"))
        if cat not in CATEGORIES or not cote or cote <= 1:
            alertes.append(f"REJET {nom} : catégorie ou cote invalide")
            continue
        try:
            debut = datetime.strptime(f"{c['date']} {c['heure']}", "%Y-%m-%d %H:%M")
        except (KeyError, ValueError):
            alertes.append(f"REJET {nom} : date ou heure invalide")
            continue
        if (debut - publication).total_seconds() < 2 * 3600:
            alertes.append(f"REJET {nom} : le match commence moins de 2 h après la publication du site ({publication:%d/%m %H:%M})")
            continue
        livre = str(c.get("bookmaker", "")).lower()
        if not any(b in livre for b in LIVRES_FR):
            alertes.append(f"REJET {nom} : bookmaker non agréé en France ({c.get('bookmaker')})")
            continue
        pb, note_marge = proba_book(c)
        pm = proba_modele(m, c)
        manuelle = nombre(c.get("proba_manuelle"))
        if pm is None and manuelle is None:
            alertes.append(f"REJET {nom} : le modèle ne peut rien calculer et aucune proba_manuelle n'est donnée")
            continue
        if c.get("type") == "mma" and pm is None:
            alertes.append(f"REJET {nom} : combat de MMA sans proba_manuelle")
            continue
        if pm is not None:
            ecart = abs(pm - pb)
            poids = POIDS_MODELE if ecart <= ECART_SEUIL else POIDS_MODELE * ECART_SEUIL / ecart
            base = poids * pm + (1 - poids) * pb
            if ecart > ECART_SEUIL:
                alertes.append(f"PRUDENCE {nom} : modèle {pm:.0f} % contre marché {pb:.0f} % — poids du modèle réduit à {poids:.0%}")
        else:
            base = manuelle
        aj = nombre(c.get("ajustement"), 0.0)
        if abs(aj) > 10:
            alertes.append(f"AVERTISSEMENT {nom} : ajustement de {aj} ramené à ±10 points")
            aj = max(-10, min(10, aj))
        if (aj or pm is None or c.get("type") == "mma") and not c.get("justification"):
            alertes.append(f"REJET {nom} : ajustement ou proba manuelle sans justification")
            continue
        pa = max(0.5, min(97.0, base + aj))
        if abs(pa - pb) > ECART_MAX:
            pa = pb + ECART_MAX * (1 if pa > pb else -1)
        value = pa / 100 * cote - 1
        cmin, cmax, pmin, mise_max, risque = CATEGORIES[cat]
        if not cmin <= cote <= cmax:
            alertes.append(f"REJET {nom} : cote {cote} hors de la plage {cat} ({cmin}-{cmax})")
            continue
        if pa < pmin:
            alertes.append(f"REJET {nom} : probabilité {pa:.0f} % trop faible pour un pari {cat}")
            continue
        if value <= 0:
            alertes.append(f"REJET {nom} : value négative ({value:+.1%}) — l'agent n'est pas plus optimiste que le bookmaker")
            continue
        kelly = (pa / 100 * cote - 1) / (cote - 1)
        mise = round(min(mise_max, max(0.25, 100 * kelly / 4)), 2)
        retenus.append({
            "passage": passage, "categorie": cat, "sport": "mma" if c.get("type") == "mma" or c.get("competition") == "MMA" else "foot",
            "type": c.get("type"),
            "competition": "+".join(dict.fromkeys([s.get("competition") or c.get("competition") for s in c.get("selections")])) if c.get("type") == "combine" and c.get("selections") else c.get("competition"), "evenement": c.get("evenement", ""),
            "match": f"{c.get('domicile')} - {c.get('exterieur')}", "date": c["date"], "heure_paris": c["heure"],
            "pari": libelle(c), "cote": f"{cote:.2f}", "bookmaker": c.get("bookmaker"),
            "proba_book": f"{pb:.0f}", "proba_agent": f"{pa:.0f}", "value": f"{value * 100:.0f}",
            "risque": risque, "mise_pct": f"{mise:g}", "analyse": c.get("analyse", ""), "sources": c.get("sources", ""),
            "statut": "en_attente", "resultat_reel": "",
            "_equipes": sorted({e for e in ([c.get("domicile"), c.get("exterieur")] + [x for s in c.get("selections", []) for x in (s.get("domicile"), s.get("exterieur"))]) if e}),
            "_detail": {"modele": None if pm is None else round(pm, 1), "manuelle": manuelle, "ajustement": aj,
                        "marge": note_marge, "kelly_entier": round(kelly * 100, 2)},
        })

    # Sélection finale : on garde TOUS les paris valables, sans maximum, en retirant seulement les doublons.
    # Passage du vendredi (ou du week-end) : minimums 6 safe, 3 fun, 1 hyperfun.
    # Passage du lundi : pas de minimum, on publie ce qui est valable.
    vendredi = maintenant.weekday() in (4, 5, 6)
    retenus.sort(key=lambda r: (list(QUOTA).index(r["categorie"]), -float(r["value"])))
    # ANTI-RÉPÉTITION : une équipe (ou un combattant) n'apparaît que dans UN seul pari, combinés compris.
    # Pour chaque match, on garde le pari qui a la meilleure value.
    final, equipes_prises = [], set()
    for r in sorted(retenus, key=lambda r: -float(r["value"])):
        if equipes_prises & set(r["_equipes"]):
            continue
        final.append(r); equipes_prises |= set(r["_equipes"])
    final.sort(key=lambda r: (list(QUOTA).index(r["categorie"]), r["date"], r["heure_paris"]))
    for r in final:
        r.pop("_equipes", None)
    nb_mma = sum(1 for r in final if r["sport"] == "mma")
    if any(c.get("type") == "mma" for c in candidats) and nb_mma < MMA_OBJECTIF:
        alertes.append(f"MANQUE : {nb_mma} pari(s) MMA sur l'objectif de {MMA_OBJECTIF} — cherche d'autres combats ou des paris fun/hyperfun (méthode de victoire, outsider, combat à la décision ou non)")
    nb_ldc = sum(1 for r in final if r["competition"] == "LDC")
    matchs_ldc = {f"{c.get('domicile')} - {c.get('exterieur')}" for c in candidats if c.get("competition") == "LDC" and c.get("type") != "combine"}
    if matchs_ldc and nb_ldc < len(matchs_ldc):
        alertes.append(f"INFO : {nb_ldc} pari(s) Ligue des champions pour {len(matchs_ldc)} matchs étudiés (objectif : un pari par match quand il y a une value)")
    if vendredi:
        for cat, q in QUOTA.items():
            pris = sum(1 for r in final if r["categorie"] == cat)
            if pris < q:
                alertes.append(f"MANQUE : {pris} pari(s) {cat} valable(s) sur {q} au minimum (passage du vendredi)")
    else:
        alertes.append(f"INFO : passage du lundi, pas de minimum ({len(final)} pari(s) valable(s))")
    types = {r["type"] for r in final}
    for t in ("resultat", "buteur", "passeur"):
        if final and not (t in types or (t == "resultat" and "combine" in types)):
            alertes.append(f"MANQUE : aucun pari de type {t} dans la sélection")
    livres = [r["bookmaker"].lower() for r in final]
    pref = sum(1 for b in livres if any(p in b for p in LIVRES_PREFERES))
    if final and pref < len(final):
        alertes.append(f"INFO : {len(final) - pref} pari(s) sur un autre bookmaker que Winamax ou Betclic (vérifier qu'aucune cote Winamax/Betclic n'était disponible)")
    for k, r in enumerate(final, 1):
        r["id"] = f"{passage}-{k:02d}"

    lignes_sheet = [COLONNES] + [[str(r.get(k, "")) for k in COLONNES] for r in final]
    Path(dst).write_text(json.dumps({"paris": final, "lignes": lignes_sheet, "alertes": alertes}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"SÉLECTION ({'vendredi : minimum 6/3/1' if vendredi else 'lundi : sans minimum'}) : {len(final)} pari(s) — " + ", ".join(f"{sum(1 for r in final if r['categorie'] == c)} {c}" for c in QUOTA))
    for r in final:
        d = r["_detail"]
        print(f"- [{r['categorie']}] {r['match']} | {r['pari']} | cote {r['cote']} ({r['bookmaker']}) | book {r['proba_book']} % | agent {r['proba_agent']} % (modèle {d['modele']}, ajust. {d['ajustement']:+g}) | value {r['value']} % | mise {r['mise_pct']} %")
    for a in alertes:
        print(a)


def bilan(src, prec, dst):
    donnees = json.loads(Path(src).read_text(encoding="utf-8"))
    paris = json.loads(Path(prec).read_text(encoding="utf-8"))
    if isinstance(paris, dict):
        paris = paris.get("paris", [])
    if paris and isinstance(paris[0], list):
        paris = lignes(paris)
    scores = lignes(donnees.get("Scores"))
    out = []
    for p in paris:
        dom, ext = (p.get("match", "").split(" - ", 1) + [""])[:2]
        if p.get("sport") == "mma" or p.get("type") == "mma":
            out.append({**p, "statut_propose": "?", "note": "combat de MMA : vérifier le résultat à la main (ufc.com, ufcstats, tapology)"})
            continue
        sc = next((s for s in scores if s.get("competition") == p.get("competition") and meme_nom(s.get("domicile"), dom) and meme_nom(s.get("exterieur"), ext)), None)
        statut, note = "?", "match introuvable dans Scores"
        if sc and sc.get("statut") in ("reporte", "annule"):
            statut, note = "annule", f"match {sc['statut']}"
        elif sc and sc.get("statut") == "termine":
            i, j = int(sc["score_dom"]), int(sc["score_ext"])
            pari = p.get("pari", "")
            reg = {f"Victoire de {dom}": i > j, "Match nul": i == j, f"Victoire de {ext}": i < j,
                   f"Victoire {de(dom)}": i > j, f"Victoire {de(ext)}": i < j,
                   f"{dom} ou nul": i >= j, f"{ext} ou nul": i <= j, f"{dom} ou {ext} (pas de nul)": i != j,
                   "Plus de 1,5 but": i + j >= 2, "Plus de 2,5 buts": i + j >= 3, "Moins de 2,5 buts": i + j <= 2,
                   "Moins de 3,5 buts": i + j <= 3, "Les deux équipes marquent": i > 0 and j > 0,
                   "Au moins une équipe ne marque pas": i == 0 or j == 0}
            if p.get("type") == "resultat" and pari in reg:
                statut, note = ("gagne" if reg[pari] else "perdu"), f"score {i}-{j}"
            elif p.get("type") == "buteur":
                joueur = pari.replace(" buteur", "")
                buteurs = sc.get("buteurs", "")
                if buteurs:
                    nom = norm(joueur)[-1] if norm(joueur) else ""
                    marque = any(nom and nom in norm(x) for x in re.split(r"[,/]", buteurs) if "csc" not in x.lower())
                    statut, note = ("gagne" if marque else "perdu"), f"buteurs : {buteurs}"
                elif i + j == 0:
                    statut, note = "perdu", "0-0"
                else:
                    note = "buteurs non renseignés : vérifier"
            else:
                note = f"score {i}-{j} : à vérifier à la main (passeur ou combiné)"
        out.append({**p, "statut_propose": statut, "note": note, "resultat_reel": note if statut != "?" else ""})
    Path(dst).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for p in out:
        print(f"- {p.get('id')} {p.get('match')} | {p.get('pari')} → {p['statut_propose']} ({p['note']})")


def calibration(src):
    """Bilan d'apprentissage à partir de l'onglet Historique_paris (donnees.json)."""
    donnees = json.loads(Path(src).read_text(encoding="utf-8"))
    h = [p for p in lignes(donnees.get("Historique_paris")) if p.get("statut") in ("gagne", "perdu")]
    if not h:
        print("Aucun pari terminé dans Historique_paris : pas encore de bilan.")
        return
    def ligne(nom, ps):
        n = len(ps); g = sum(p["statut"] == "gagne" for p in ps)
        annonce = sum(nombre(p.get("proba_agent"), 0) for p in ps) / n
        mises = sum(nombre(p.get("mise_pct"), 0) for p in ps) or 1
        gain = sum(nombre(p.get("mise_pct"), 0) * ((nombre(p.get("cote"), 1) - 1) if p["statut"] == "gagne" else -1) for p in ps)
        brier = sum((nombre(p.get("proba_agent"), 0) / 100 - (p["statut"] == "gagne")) ** 2 for p in ps) / n
        ecart = 100 * g / n - annonce
        avis = "trop optimiste" if ecart < -8 and n >= 8 else "trop prudent" if ecart > 8 and n >= 8 else "correct" if n >= 8 else "échantillon trop petit"
        print(f"| {nom} | {n} | {g} | {100*g/n:.0f} % | {annonce:.0f} % | {gain/mises*100:+.0f} % | {brier:.3f} | {avis} |")
    print("| Groupe | Paris | Gagnés | Taux réel | Proba annoncée | Rendement | Brier | Diagnostic |")
    print("|---|---|---|---|---|---|---|---|")
    ligne("Tous", h)
    for cle in ("categorie", "sport", "type", "competition", "bookmaker"):
        for v in sorted({p.get(cle, "") for p in h}):
            ligne(f"{cle} = {v}", [p for p in h if p.get(cle, "") == v])
    print("Brier : 0 = parfait, 0,25 = pas mieux qu'une pièce à pile ou face. Diagnostic à partir de 8 paris.")


if __name__ == "__main__":
    cmd, *args = sys.argv[1:]
    {"evaluer": evaluer, "bilan": bilan, "calibration": calibration}[cmd](*args)
