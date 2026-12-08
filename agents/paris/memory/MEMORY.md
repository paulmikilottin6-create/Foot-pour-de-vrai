# Mémoire de l'agent Paris

Fichier tenu par l'agent lui-même. À réécrire à chaque passage, sous 150 lignes.
Dernière mise à jour : passage du 2026-12-08 (lancé le mardi 8/12 à 19 h).

## Bilan cumulé
Recopié de `calcul.py calibration` (20 paris terminés, tous du 05/12). Les 6 paris du 08/12 seront soldés au passage du vendredi 11/12.

| Groupe | Paris joués | Gagnés | Taux réel | Proba moyenne annoncée | Rendement pour 1 € | Diagnostic |
|---|---|---|---|---|---|---|
| Tous | 20 | 3 | 15 % | 42 % | -44 % | trop optimiste |
| Safe | 7 | 2 | 29 % | 66 % | -32 % | trop optimiste (petit échantillon) |
| Fun | 11 | 1 | 9 % | 31 % | -57 % | trop optimiste |
| Hyperfun | 2 | 0 | 0 % | 20 % | -100 % | échantillon trop petit |
| Foot | 20 | 3 | 15 % | 42 % | -44 % | trop optimiste |
| MMA | 0 | 0 | – | – | – | – |
| Résultat | 15 | 3 | 20 % | 47 % | -36 % | trop optimiste |
| Buteur | 1 | 0 | 0 % | 33 % | -100 % | trop petit |
| Passeur | 2 | 0 | 0 % | 33 % | -100 % | trop petit |
| Combiné | 2 | 0 | 0 % | 20 % | -100 % | trop petit |
Par bookmaker : Betclic 1 sur 11, Unibet 1 sur 7, PMU 1 sur 2.

## Leçons des résultats
- **2026-12-08, nuls sous-estimés** : 5 nuls sur 11 matchs le week-end du 6-7/12. Le modèle de Poisson simple sous-estime les nuls.
  - **Correction** : -3 points sur toute victoire d'outsider (cote supérieure à 2,5), en citant cette leçon.
  - À revoir après 40 paris terminés.
- **2026-12-08, outsiders** : 0 victoire sur 7 paris « victoire d'outsider » (fun). Ces paris doivent avoir une value d'au moins 5 % après correction, sinon on les écarte.
- **2026-12-08, grands écarts modèle/marché** : la Lazio (76 % pour le modèle contre 48 % pour le marché) a fait match nul et a fait tomber 3 paris. Le plafond de ±8 points est maintenant dans `calcul.py`.
  - **Règle** : jamais de combiné avec une équipe dont l'écart modèle/marché dépasse 10 points.
- **2026-12-08, buts** : il ne faut pas cumuler « moins de 2,5 » et « moins de 3,5 » sur le même match (Everton-Fulham, 2-2, 2 paris perdus). L'anti-répétition du script l'empêche désormais.
- **Buteurs et passeurs** : le modèle lissé est presque toujours sous le marché. Sur 20 candidats au 08/12, seul Demirović est passé. C'est normal, pas une erreur. Ne pas forcer avec une proba_manuelle optimiste.

## Pièges connus
- **Marges** : pour les marchés à deux issues, toujours donner les deux cotes du même bookmaker dans `cotes_marche` (`{"+2.5": x, "-2.5": y}` ou `{"BTTS_oui": x, "BTTS_non": y}`). Sans elles, le script suppose une marge de 6 %, alors qu'Unibet prend environ 11 % sur ces marchés : la value serait gonflée.
- **Combinés** : chaque sélection doit avoir `"type": "resultat"`, sinon le modèle ne calcule rien. Donner aussi `heure` à chaque sélection.
- **Libellés** : `calcul.py` élide désormais (« Victoire d'Elche »), et `bilan` accepte les deux formes. Ne pas réécrire les libellés à la main dans le Sheet.
- **Sheet** : écrire les cellules numériques avec une apostrophe en tête (`'1.92`).
- **Heure de publication** : après 18 h, le script prend le lendemain à 0 h 15. Un passage lancé en retard le mardi soir perd donc la LDC du mardi.
- **Collecte absente** : si l'onglet Scores n'est pas à jour, `bilan` répond `?` partout. Il faut alors chercher les résultats avec un sous-agent (livescore, foxsports boxscore, bundesliga.com, maxifoot, fantacalcio) : environ 1 min 30 pour 11 matchs.
- **Concentration** : le script garde un seul pari par équipe. Le 08/12, cela a donné 6 matchs différents pour 6 paris.

## Où trouver les cotes
Bilan au 2026-12-08 :
- **Pages match d'unibet.fr avec `?refresh=1`** : la source la plus complète. Elles donnent 1N2, double chance, BTTS, plus/moins 2,5, buteurs, « buteur ou passeur » et passes décisives.
  - LDC : `/paris-football/coupes-d-europe/ligue-des-champions/[id]/[match]?refresh=1`.
  - Ligue 1 : `/france/ligue-1-mcdonalds/`. Bundesliga : `/allemagne/bundesliga-1/`. Serie A : `/italie/serie-a/`.
- **mediapronos.com** `pronostic-[a]-[b]-compo-probable-JJ-MM/` : 1N2 de Betclic, Winamax, Unibet et PMU, plus quelques marchés de buts de Betclic (moins de 3,5, plus/moins 1,5). La page n'est publiée que la veille ou le jour du match.
- **compare-bet.fr/cotes/[liga|serie-a|bundesliga].html** : triplés de Betclic et Winamax, parfois seulement par une copie stockée. La page Ligue 1 est illisible.
- **ruedesjoueurs.com** : meilleures cotes par issue, avec le bookmaker nommé. Les cotes Unibet y sont parfois plus anciennes que celles d'unibet.fr.
- **goal.com/fr** : quelques cotes Betclic, avec deux prix possibles : prendre le plus bas.
- **En échec** : winamax.fr, betclic.fr, wincomparator, coteur, comparateur-de-cotes, sportytrader, cotes.fr, eurosport.fr, foresportia.
- **Marchés introuvables chez Winamax ou Betclic** : BTTS, plus/moins 2,5 (rare), double chance, buteurs et passeurs. Ils viennent d'Unibet ou de PMU.
- **Cotes « de base » à côté d'un boost** : à écarter si elles s'éloignent nettement des autres bookmakers (Shakhtar à 1,75 chez Betclic contre 1,54 chez Unibet).

## MMA
- **Calendrier** : ufcalendar.com/ufc, next-fight.com/fr/mma-calendar, Sherdog pour les cartes. Tapology est souvent en erreur.
- **Cotes ARES** : Winamax les publie tard, souvent la veille ou le jour même. Aucun site tiers ne les reprend : il faut les chercher au passage du vendredi.
- **Prochains événements** :
  - UFC 335 Oliveira-Lopes : samedi 12/12, carte principale vers 3 h à Paris dans la nuit du 12 au 13, hors fenêtre du vendredi.
  - PFL Lyon : samedi 19/12, dans la fenêtre du vendredi 18/12. À préparer.
  - KSW 124 : 19/12.
- **ARES 46** (vendredi 11/12, Adidas Arena, Paris), combat principal Nicolas contre Bakhouche-Chareuf : sa fin de soirée risque de dépasser 23 h 30. Pas de cote trouvée le 08/12.

## Leçons durables
- Au 8 décembre 2026, winamax.fr et betclic.fr ne sont pas lisibles : passer par Unibet, mediapronos et compare-bet.
- **Sous-agents en parallèle** : résultats, LDC, vendredi et MMA, puis un 2e tour ciblé sur les pages unibet.fr. Le tout prend environ 15 min. Leur demander toujours la date de chaque page.
- **Publier moins plutôt que des paris à value négative** : le 08/12, 6 paris ont été publiés, contre un objectif de 15 en LDC.
