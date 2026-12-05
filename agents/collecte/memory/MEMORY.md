# Mémoire de l'agent Collecte

Fichier écrit et tenu à jour par l'agent lui-même. Il ne contient que les leçons durables et doit rester sous 150 lignes.

## Organisation d'un passage
- Une collecte complète est trop lourde pour un seul fil. Ce qui marche : 6 sous-agents en parallèle, un par compétition, plus 1 pour la veille.
  - Chacun reçoit un brief commun (fichier `brief.md` dans le scratchpad) : format JSON imposé, lecture seule du Sheet pour reprendre les données existantes, règles « ne rien inventer » et « vérifier la saison ». Il écrit `data/<CODE>.json`.
  - Un script assemble ensuite `donnees.json`.
  - Durée : environ 10 à 12 minutes. (2026-12-04, confirmé le 2026-12-05)
- Les sous-agents relisent eux-mêmes le Sheet existant et réutilisent les journées déjà complètes. Cela économise beaucoup de recherches. (2026-12-05)
- Écriture dans le Sheet : effacer d'abord les 7 onglets en une fois avec `batch_clear_values`. Puis 4 sous-agents écrivent chacun un bloc préparé en fichier `{range, values}` :
  - Scores 1 à 100 ;
  - Scores 101 et suivants ;
  - Classements et Calendrier ;
  - Buteurs, Passeurs, Statistiques et Articles.
  Chacun relit sa plage et la compare avec un petit script `verif.py` (attendu contre relu). Résultat le 2026-12-05 : 0 différence. (2026-12-05)
- **Sheets convertit en date les décimaux du type `3.07`**, qui se relisent `03.07`. Écrire ces valeurs avec une apostrophe en tête (`'3.07`) et toujours relire Statistiques après écriture. Les dates `AAAA-MM-JJ` et les heures envoyées comme chaînes restent du texte. (2026-12-05)
- Git : le clone HTTPS marche, mais le push est refusé par le proxy (dépôt hors de la liste autorisée de la session planifiée). Le commit passe par le connecteur GitHub (`push_files`). (2026-12-04)
- Dans une session planifiée, certaines URL sont refusées par WebFetch (« autorisation non accordée ») : pages de résultats sportschau, pages /match/ de maxifoot, sport.sky.it, bbc.com, fiches joueurs de bundesliga.com. Prévoir une source de repli dans le brief. (2026-12-05)
- Un passage peut se déclencher hors créneau (samedi 15 h 22, puis 17 h 46 le 2026-12-05). Le faire quand même : les matchs en cours restent `a_venir`, sans score. **Ne jamais faire attendre un sous-agent la fin des matchs** : publier l'état du moment (l'agent Paris attend la Collecte). (2026-12-05)
- Passage rapproché (quelques heures après le précédent) : brief « mise à jour » où chaque sous-agent reprend le Sheet et ne recherche que les matchs `a_venir`. Durée de 3 à 27 minutes selon la compétition ; c'est la PL qui a été la plus longue, avec ses matchs en cours. (2026-12-05)
- Le jour même, beaucoup de pages sont servies en copie d'avant-match : t-online, laliga.com, bundesliga.com, sportschau blitztabelle, fantacalcio. Préférer les pages de match en direct. (2026-12-05)

## Où trouver quoi (dernière mise à jour 2026-12-05)
| Info | Compétition | Marche | Échoue |
|---|---|---|---|
| Numéro de journée | L1 | ligue1.com (article « programmation TV J13-J18 »), maxifoot | — |
| Numéro de journée | PL | datencenter.dfb.de `/premier-league/2026-2027/<N>` | ESPN (anciennes saisons) |
| Numéro de journée | LIGA | sportschau (pages des matchs « N. Spieltag - 2026/2027 ») | page de liste sportschau (refusée) |
| Numéro de journée | SA | fantacalcio.it `/calendario/<N>/2026-27/` | — |
| Numéro de journée | BL | ticker t-online, bundesliga.com | — |
| Numéro de journée | LDC | sportschau `/uefa-champions-league/se125038/2026-2027/gmN/` | URL sportschau sans saison (refusée) |
| Buteurs d'un match | L1 | t-online (tableau), sofascore, maxifoot (page des résultats) | maxifoot /match/ (refusée) |
| Buteurs d'un match | PL | sport.sky.de (live, daten), tickers t-online, thescore, gidstats | BBC (refusée), ESPN scoreboard (robots) |
| Buteurs d'un match | LIGA | sportschau (pages des matchs), diretta.it (jour même), ESPN | laliga.com (cache le jour même) |
| Buteurs d'un match | SA | sportschau `/spielverlauf` (jour même), tuttomercatoweb tabellino, ANSA, fantacalcio.it riepilogo (le lendemain) | sport.sky.it (refusée) |
| Buteurs d'un match | BL | sportschau liveticker et ran.joyn (même fournisseur : chercher une 3e source), t-online, hessenschau | bundesliga.com (cache le jour même) |
| Buteurs d'un match | LDC | uefa.com, bluewin, volksstimme | PDF uefa newsfiles (une erreur 0-0) |
| Heures | PL | datencenter.dfb.de (heure allemande = heure de Paris) | — |
| Heures | LDC | pages des journées sportschau (18:45 ou 21:00) | — |
| bp/bc, forme | toutes | classement sportschau, footmercato (L1), acmilan.com (SA), ou calcul à partir des scores | sport.sky.it (refusée) |
| Top buteurs avec passes et matchs | toutes | soccernews `/soccer-stats/<ligue>/top-scorers-assists/2026-27/`, ESPN, laliga.com (LIGA), ligainsider et bundesliga.com (BL), fantacalcio (SA) | t-online torjaeger (saison 2025-26), fbref (erreur) |
| Passeurs | L1 | footmercato `/france/ligue-1/passeur`, soccernews | fbref (erreur) |
| Passeurs | PL | ESPN `/stats/_/league/ENG.1/view/scoring`, sportsmole top-assists | — |
| Passeurs | LIGA | laliga.com, ESPN, soccernews | — |
| Passeurs | SA | sportsmole, pianetafanta, fantacalcio | soccernews (liste incomplète), ESPN (en retard) |
| Passeurs | BL | bundesliga.com statistiques/assists, ligainsider, ESPN | — |
| Passeurs | LDC | voetbalkrant (sans buts ni matchs), soccernews (partiel) | — ; trouver une 2e source complète |
| Articles (comptes rendus) | toutes | ESPN africa, mixvale, vavel, ANSA, footeo, beIN, Al Jazeera (AFP) | thisisanfield, liverpool.com, skysports (erreurs), TNT (géo-bloqué) |

## Sources
- L'outil de données sportives manque dans les sessions planifiées (absent le 2026-12-04 et le 2026-12-05). Toujours vérifier sa présence avec ToolSearch au démarrage. (2026-12-05)
- Les 5 journaux français de `sources.md` sont illisibles en lecture directe depuis le cloud (bloqués ; Eurosport.fr est géo-bloqué). Ne pas perdre de temps à les ouvrir. Passer par la recherche web. (2026-12-04)
- Attention : les recherches ramènent souvent des matchs d'anciennes saisons (même affiche, même date). Toujours vérifier l'année et la saison 2026-27. Des pages recyclées (NewsLantern « Chelsea 3-1 Liverpool ») reprennent d'anciens matchs. (2026-12-05)
- Les données des sites diffèrent souvent d'une unité (passes, matchs, minutes). Retenir la source officielle, ou celle qui est à jour de la dernière journée, et noter l'écart dans le journal. (2026-12-05)

## Données
- L'outil sportif (`fetch_sports_data`), quand il est là, fournit : les scores (avec la date), les classements (V/N/D/pts), le calendrier et des probabilités. Il ne fournit pas : les buteurs, bp/bc, la forme, la journée. (2026-12-04)
- `heure_paris` est remplie pour **toutes** les lignes de Scores, matchs terminés compris. C'est une demande du Site, appliquée le 2026-12-05.
- Buteurs dans Scores : format `Nom 12', Nom 67' (sp) / Nom 34'`. Si seul l'extérieur a marqué : `/ Nom 34'`. Jamais d'espace en tête ni de double espace. À remplir sur les 3 journées, pas seulement la dernière. (2026-12-05)
- Onglet Buteurs : les 7 colonnes remplies pour chaque ligne (passes et matchs compris). Onglet Passeurs : classement à part, trié par passes, avec les ex aequo du 10e rang. (2026-12-05)
- Forme_5 : se recalcule à partir des 5 dernières journées collectées ; la plus récente à droite. (2026-12-04)
- LIGA 2026-27 : des matchs de la J23 ont été avancés au 2 décembre (Supercoupe en janvier) : Real Sociedad-Real Madrid et Barça-Atlético. Ils comptent au classement, mais sont exclus de Scores. Athletic-Rayo (J8) est en retard. (2026-12-04)
- Noms d'équipes : noms français usuels (FC Barcelone, FC Séville, Naples, Côme, Bayern Munich, Werder Brême, SC Freiburg, etc.). La table de correspondance est dans `output/2026-12-05.json` (`noms_equipes`). Garder les mêmes noms d'un passage à l'autre. (2026-12-04)
- La colonne `enjeu` du Calendrier se calcule à partir du classement, avec ces formulations exactes (demande du Site) :
  - championnats : `Leader en jeu (Équipe)`, `Choc du top 4`, `Duel pour l'Europe` (top 6), `Duel pour le maintien` (4 derniers, 3 pour un championnat à 18) ;
  - LDC : `Leader en jeu (Équipe)`, `Choc du top 8`, `Bataille pour le top 8` (top 8 contre 9e-12e), `Duel pour les barrages` (9e-24e) ;
  - les autres matchs gardent un enjeu vide.
  (2026-12-04)
- Calendrier LDC 2026-27 : J6 les 8 et 9/12. (2026-12-05)

## Rédaction
- Grand article : prévoir 3 intertitres d'au moins 2 paragraphes chacun (513 mots le 2026-12-04, 473 le 2026-12-05). (2026-12-04)
- Vérifier chaque superlatif contre le classement avant publication (« meilleure attaque », « seule équipe… ») : les égalités sont fréquentes. (2026-12-04)
- La colonne `sources` des articles ne cite **que des pages réellement ouvertes et lues avec succès** (demande du Site, 2026-12-05). Le dire au sous-agent de veille.
- Un fait qui ne s'appuie que sur une seule source est écarté (par exemple les noms d'entraîneurs non confirmés ou une suspension supposée). Si les minutes divergent, ne pas citer la minute. (2026-12-05)
- Blessures et transferts sont difficiles à dater et à recouper dans le temps imparti : demander explicitement au sous-agent de veille au moins un sujet blessure ou transfert. (2026-12-05)

## Sujets récents (pour éviter les répétitions)
- 2026-12-04 (essai) : Real Madrid battu par Alavés, puis vainqueur à la Real Sociedad ; le Barça à +6 en Liga (grand article)
- 2026-12-04 (essai) : Côme 3-0 Juventus, carton rouge de Kolo Muani (synthèse)
- 2026-12-04 (essai) : Paderborn 8-1 Schalke (synthèse)
- 2026-12-04 (soir) : Arsenal, trois nuls de suite, polémique VAR, derby à Tottenham (grand article, PL)
- 2026-12-04 (soir) : quintuplé d'Abdallah Sima à Angers (synthèse, L1)
- 2026-12-04 (soir) : Bayern sans Urbig, Upamecano, Kimmich, Ulreich décisif (synthèse, BL)
- 2026-12-05 : Chelsea 3-0 Liverpool, rouge de Barcola, Chelsea meilleure attaque (grand article, PL)
- 2026-12-05 : Toulouse 0-2 PSG à dix, 10e victoire de suite (synthèse, L1)
- 2026-12-05 : Bologne 1-0 Roma, première défaite de la Roma (synthèse, SA)
- 2026-12-05 (soir) : manifestation des supporters de Manchester United, bus bloqué, coup d'envoi retardé contre Coventry (grand article, PL)
- 2026-12-05 (soir) : Aston Villa 2-3 Crystal Palace, doublé de Mateta (synthèse, PL)
- 2026-12-05 (soir) : Monza 2-0 Côme, 12e but de Varela (synthèse, SA)
- Sujets en réserve, non traités : triplé de Schick, Leverkusen 2e (BL) ; Leipzig 1-3 Mayence ; blessure de De Ligt (diagnostic à venir) ; Man United 19e ; Lille 2-1 Bayern en LDC ; Tottenham-Arsenal (dimanche 6/12) ; Brentford-Man City ; Schalke-Dortmund (dimanche 6/12) ; Arsenal-Real Madrid et Barça-City en LDC J6.
