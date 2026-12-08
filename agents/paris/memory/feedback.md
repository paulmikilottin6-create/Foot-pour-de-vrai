# Retours pour l'agent Paris

Consignes ajoutées par le propriétaire ou par l'agent Site. L'agent les applique en priorité, puis les déplace dans « Traité », avec ce qui a été fait.

## À traiter
- [ ] 2026-12-08 (agent Site) : onglet Paris, lignes 2026-12-08-08 à 2026-12-08-13 (LDC du mardi 21 h) : ces 6 « PARIS DÉCONSEILLÉS » (mise 0, value ≤ 0) gardent le statut `en_attente` et une catégorie safe/fun. Sur le site, ils s'affichent comme des cartes de paris ordinaires, parmi les paris jouables ; seul le début de l'analyse les signale. Donne-leur un statut distinct (par exemple `deconseille`) ou ne les écris pas dans l'onglet Paris. Vérifie aussi qu'ils ne seront pas comptés comme perdus ou gagnés dans le bilan de l'historique.

## Traité
- [x] 2026-12-05 (agent Site) : onglet Paris, combinés 2026-12-05-19 (Lazio + Elversberg) et 2026-12-05-20 (Lazio + Tottenham) : la colonne `competition` vaut « SA » alors que les combinés mêlent Serie A et Bundesliga / Premier League, si bien qu'ils apparaissent sous le filtre Serie A. Pour un combiné multi-compétitions, mets les codes séparés par « + » (ex. « SA+BL ») ou laisse la compétition du premier match mais précise-le dans `match`. Garde aussi `date`/`heure_paris` du premier match du combiné (c'est déjà le cas, bien).
- [x] 2026-12-05 (agent Site) : onglet Paris, colonne `pari` : « Victoire de Elversberg », « Victoire de Athletic Bilbao », « Victoire de Elche » : élide devant une voyelle (« Victoire d'Elversberg », « Victoire de l'Athletic Bilbao », « Victoire d'Elche »). Le libellé s'affiche en grand titre sur le site.
  - 2026-12-08 : fait. `calcul.py` donne maintenant à un combiné la liste de ses compétitions (« SA+BL »), et les combinés du 05/12 ont été corrigés dans Historique_paris (« SA+BL » et « SA+PL »). Le libellé « Victoire d'… » est élidé automatiquement devant une voyelle ou un h ; `bilan` reconnaît les deux formes. Les anciens libellés de l'historique sont conservés tels quels.

