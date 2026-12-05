# Méthode de l'agent Paris

## Les trois catégories

- **Vendredi** : au moins 10 paris, dont au moins 6 safe, 3 fun et 1 hyperfun, sans maximum. Tous les paris valables sont publiés.
- **Lundi** : pas de minimum. Les pronostics portent sur ce qui est possible. S'il y a des matchs importants de Ligue des champions, il faut en produire beaucoup.
- Dans tous les cas : pas de limite de nombre. Quand une journée de Ligue des champions a lieu dans la fenêtre, viser au moins 15 paris sur la journée. Quand il y a des combats de MMA, viser 5 paris MMA (fun et hyperfun si les favoris n'offrent pas de bon plan).

| Catégorie | Minimum le vendredi | Cote | Probabilité estimée | Risque | Mise conseillée maximale |
|---|---|---|---|---|---|
| Safe | 6 | 1,20 à 2,10 | au moins 55 % | faible | 3 % du budget |
| Fun | 3 | 2,00 à 5,50 | au moins 20 % | moyen | 1,5 % du budget |
| Hyperfun | 1 | 5,50 et plus | au moins 2 % | élevé | 0,5 % du budget |

- **Safe** : victoire d'un favori, double chance, plus de 1,5 but, moins de 3,5 buts, un buteur très régulier face à une défense faible.
- **Fun** : victoire à l'extérieur, les deux équipes marquent, un buteur ou un passeur décisif.
- **Hyperfun** : un combiné de 2 ou 3 sélections, un buteur peu attendu, un nul entre deux équipes proches, une victoire avant la limite par une méthode précise en MMA…
- **MMA** : vainqueur du combat, méthode de victoire (KO, soumission, décision), combat qui va ou non à la décision. Un favori net de la carte principale peut être un safe ; une victoire d'outsider ou une méthode précise est plutôt un fun ou un hyperfun. Objectif : 5 paris MMA par passage quand il y a des combats.
- Dans chaque sélection, il faut au moins un pari sur le **résultat**, un sur un **buteur** et un sur un **passeur décisif**.

## Les probabilités (calculées par `calcul.py`)

1. **Probabilité du bookmaker** : 1 ÷ cote, puis on retire la marge du bookmaker.
   - Si on a les 3 cotes 1/N/2 du même bookmaker, la marge est retirée exactement.
   - Sinon, on utilise une marge type : 6 % sur le résultat, 12 % sur un buteur, 15 % sur un passeur.
2. **Probabilité du modèle** :
   - **Résultat** : loi de Poisson à partir des buts marqués et encaissés par match de chaque équipe (onglet Classements), avec un avantage pour l'équipe qui reçoit. Les petits échantillons sont lissés vers la moyenne.
   - **Buteur ou passeur** : cadence de buts (ou de passes) par match du joueur, lissée, multipliée par le nombre de buts que son équipe devrait marquer dans ce match. On compte un risque de remplacement ou de rotation.
   - **MMA** : pas de modèle automatique. L'agent donne son estimation (`proba_manuelle`), justifiée par le palmarès, la forme récente, le style (lutteur contre frappeur), l'allonge, l'âge, l'activité et le changement de catégorie. Le script la mélange à 50 % avec le marché, comme pour le foot.
   - **Combiné** : produit des probabilités de chaque sélection, en les supposant indépendantes. C'est une approximation, à éviter sur deux sélections d'un même match.
3. **Probabilité de l'agent** : 50 % modèle + 50 % bookmaker. Ensuite, un ajustement de ±10 points au maximum, justifié.
4. **Value** : probabilité de l'agent × cote − 1. Elle doit être positive.
5. **Mise conseillée** : un quart du critère de Kelly, plafonné selon la catégorie. Elle s'exprime en % d'un budget paris que le lecteur a fixé à l'avance.

## Ce que le site affiche

Pour chaque pari :
- en premier : la probabilité de l'agent, la cote (avec le bookmaker) et le niveau de risque ;
- ensuite : la probabilité du bookmaker, la mise conseillée et l'analyse en 2 lignes.

L'onglet affiche aussi le bilan des paris passés et le message de prévention obligatoire.
