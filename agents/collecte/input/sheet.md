# Google Sheets « Foot pour de vrai — Données »

- ID : `1pCzoEM_nwtLhBIj2NsQOvK_xoy0Ay2HAGpytLQBqcYU`
- Lien : https://docs.google.com/spreadsheets/d/1pCzoEM_nwtLhBIj2NsQOvK_xoy0Ay2HAGpytLQBqcYU/edit
- La ligne 1 de chaque onglet contient les en-têtes : ne jamais la modifier.

| Onglet | Colonnes (A → …) | Mode d'écriture |
|---|---|---|
| Scores | competition, journee, date, domicile, score_dom, score_ext, exterieur, buteurs, statut, heure_paris | remplacé |
| Classements | competition, rang, equipe, points, joues, gagnes, nuls, perdus, bp, bc, diff, forme_5 | remplacé |
| Buteurs | competition, rang, joueur, equipe, buts, passes, matchs | remplacé |
| Passeurs | competition, rang, joueur, equipe, passes, buts, matchs | remplacé (top 10 des passeurs décisifs, triés par passes) |
| Calendrier | competition, date, heure_paris, domicile, exterieur, enjeu, journee | remplacé |
| Statistiques | competition, indicateur, valeur, equipe_ou_joueur | remplacé |
| Articles | type (grand / synthese), titre, chapeau, texte, sujet (match / blessure / transfert / polemique), competition, sources, date | remplacé |
| Sources | journal, url, statut, date_heure, remarque | mis à jour (ligne 2 = dernier_passage, date en D2) |
| Paris | id, passage, categorie, sport, competition, evenement, match, date, heure_paris, type, pari, cote, bookmaker, proba_book, proba_agent, value, risque, mise_pct, analyse, sources, statut, resultat_reel | **agent Paris uniquement** : remplacé à chaque passage (tous les paris retenus) |
| Historique_paris | mêmes colonnes que Paris | **agent Paris uniquement** : ajout en fin d'onglet des paris terminés, avec leur statut |

## Formats
- `journee` (Scores et Calendrier) : le numéro seul pour un championnat (par exemple `14`) ; pour la Ligue des champions, le numéro de la journée de phase de ligue (`6`) ou le nom du tour (`8es aller`)
- `buteurs` : `Nom 12', Nom 67' (sp)` ; un côté domicile et un côté extérieur, séparés par ` / `
- `forme_5` : 5 lettres, la plus récente à droite, par exemple `VVNDV`
- `statut` (Scores) : `termine`, `a_venir` (match de la journée en cours pas encore joué : scores vides, heure dans `heure_paris`), `reporte` ou `annule`
- `texte` (Articles) : paragraphes séparés par une ligne vide, intertitres commençant par `## `
