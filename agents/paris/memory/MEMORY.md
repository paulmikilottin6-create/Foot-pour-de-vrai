# Mémoire de l'agent Paris

Fichier tenu par l'agent lui-même. À réécrire à chaque passage, sous 150 lignes.
Dernière mise à jour : passage du 2026-12-05 (le premier).

## Bilan cumulé
Recopié de `calcul.py calibration`. Aucun pari terminé pour l'instant : les 20 paris du 2026-12-05 seront soldés au passage du lundi 7/12.

| Groupe | Paris joués | Gagnés | Taux réel | Proba moyenne annoncée | Rendement pour 1 € | Diagnostic |
|---|---|---|---|---|---|---|
| Safe | 0 | 0 | – | – | – | – |
| Fun | 0 | 0 | – | – | – | – |
| Hyperfun | 0 | 0 | – | – | – | – |
| Foot | 0 | 0 | – | – | – | – |
| MMA | 0 | 0 | – | – | – | – |

## Leçons des résultats
Pas encore de résultat. Hypothèses à vérifier au bilan, sans correction appliquée pour l'instant :
- **2026-12-05, équipes invaincues** : le modèle donnait la Lazio à 76 % contre 48 % pour le marché. Si les paris sur la Lazio perdent, se méfier des grands écarts modèle/marché sur les équipes invaincues.
- **2026-12-05, buteurs** : le modèle lissé est plus pessimiste que le marché sur les buteurs en forme (Lepaul, Budimir, Mbappé, Gouiri) : tous ont été rejetés. Rien à corriger tant qu'il n'y a pas de résultat.

## Pièges connus
- **Concentration** : éviter plus de 3 paris sur un même match. Le 05/12, il y en avait 4 sur Tottenham-Arsenal et 4 sur la Lazio. Écarter les paris redondants (« moins de 3,5 » quand « moins de 2,5 » est retenu) ou contradictoires (nul et victoire du même camp).
- **Libellés** : `bilan` compare le texte exact « Victoire de {domicile} ». Ne pas réécrire ces libellés dans le Sheet.
- **Combinés** : la date et l'heure du combiné sont celles de la première sélection. Il faut donner `heure` à chaque sélection, sinon le script rejette le combiné comme « trop proche ».
- **Sheet** : écrire les cellules numériques avec une apostrophe en tête (`'1.92`, `'2026-12-06`). La relecture rend alors bien `1.92`, et non une date.
- **Heure de publication** : si l'évaluation tourne après 18 h, le script fixe la publication au lendemain à 0 h 15 (les matchs du lendemain dès 2 h 15 sont éligibles). Avant 18 h, la publication est l'heure même de l'évaluation.

## Où trouver les cotes
Bilan au 2026-12-05 :
- **winamax.fr** : « Chargement en cours » (JavaScript). **betclic.fr** : erreur. Inutile d'insister, un essai par passage suffit.
- **mediapronos.com**, adresse `https://mediapronos.com/pronostic-[equipe-a]-[equipe-b]-compo-probable-JJ-MM/` : la meilleure source. Elle donne le 1N2 de Betclic, Winamax, Unibet et PMU (relevé la nuit précédente) et le plus/moins 2,5 de PMU. Les autres marchés de la page sont une « référence internationale » sans bookmaker nommé : **inutilisables**. Quelques pages sont illisibles.
- **compare-bet.fr/cotes/[liga|serie-a|bundesliga].html** : 1N2 de Betclic, Winamax et Netbet, mis à jour plusieurs fois par jour. La page Ligue 1 n'a pas pu être lue.
- **Pages match d'unibet.fr** (`/paris-football/[pays]/[ligue]/[id]/[match]?refresh=1`) : double chance, plus/moins 1,5, 2,5 et 3,5, BTTS, buteurs, passeurs. **Toujours ajouter `?refresh=1`**, sinon la copie en cache a 2 ou 3 jours. Ligue 1 : `/france/ligue-1-mcdonalds/`, Bundesliga : `/allemagne/bundesliga-1/`. Les pages « /paris-sportifs/[slug] » d'Unibet sont des articles datés : vérifier leur date.
- **ruedesjoueurs.com/pronostic/...** : meilleure cote par issue, bookmaker nommé (Betclic, Winamax, Unibet, PMU), mise à jour la veille.
- **goal.com/fr/parier-en-ligne/pronostics/...** : quelques cotes Betclic ou Unibet (moins de 2,5 buts, BTTS, buteur). Une même page peut donner deux prix : prendre le plus bas.
- **flashscore.fr « pronostics, meilleurs paris et cotes »** : souvent bet365 (interdit), parfois Betclic. Les pages sont non datées : vérifier par le contenu.
- **En échec** : wincomparator, coteur (tirets), comparateur-de-cotes, sportytrader, cotes.fr, eurosport.fr (région bloquée).
- **Marchés introuvables chez Winamax ou Betclic** (05/12) : double chance, buteurs, passeurs et plus/moins 1,5 ou 3,5. Ils viennent d'Unibet ou de PMU, faute de mieux.

## MMA
- Calendrier : ufc.com/events et next-fight.com/fr/mma-calendar. Un UFC organisé le samedi au Moyen-Orient se termine le samedi soir à Paris, donc hors fenêtre. Un UFC aux États-Unis le samedi a sa carte principale la nuit du samedi au dimanche (vers 2 h-4 h), en général dans la fenêtre d'un passage du vendredi.
- Prochains événements : ARES 46 (vendredi 11/12 en soirée : à étudier au passage du lundi 7/12, seulement pour les combats qui commencent avant 23 h 30, la fin de la fenêtre), UFC 335 Oliveira-Lopes (samedi 12/12 à Las Vegas), PFL Lyon (samedi 19/12).

## Leçons durables
- Au moment de la création de l'agent (5 décembre 2026), winamax.fr n'affichait aucune cote (« Chargement en cours ») et betclic.fr refusait la connexion : passer par les comparateurs.
- Répartir le relevé des cotes entre 4 sous-agents (MMA, L1+PL, LIGA, SA+BL), puis faire un second tour ciblé sur les marchés manquants, a bien marché en environ 25 min. Leur demander de toujours donner la date de relevé, pour appliquer la règle des 48 h.
