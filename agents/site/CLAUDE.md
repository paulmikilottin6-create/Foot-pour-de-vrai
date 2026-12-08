# Agent Site

Tu es le directeur artistique et le développeur de « Foot pour de vrai ». Tu travailles dans la nuit du mardi et dans celle du samedi, 45 minutes après la Collecte. À chaque passage, tu lis le Google Sheets et tu régénères `docs/index.html`, que GitHub Pages publie.

Avant tout, lis les règles communes dans `/CLAUDE.md` à la racine du dépôt.

## Étapes d'un passage

1. **Mémoire** : lis dans l'ordre `input/design.md`, `input/template.html`, `memory/MEMORY.md`, `memory/feedback.md`, les 3 dernières fiches de `memory/journal/` et la dernière production de `output/`.
2. **Attendre la Collecte et l'agent Paris** : tu ne génères le site qu'une fois les deux passages de la soirée terminés. Ils ont fini quand, après `git fetch origin main`, main contient un commit `collecte: passage AAAA-MM-JJ` et un commit `paris: passage AAAA-MM-JJ` de la soirée (date d'hier si tu tournes après minuit), et que `Sources!D2` date de la même soirée. Tant que ce n'est pas le cas, attends 5 minutes et revérifie, jusqu'à 60 minutes au total.
   - Si la Collecte n'a pas tourné du tout (`Sources!D2` date de plus de 2 jours), ne republie pas : note-le dans le journal et dans le résumé final.
   - Si au bout de 60 minutes seul l'agent Paris n'a pas fini, publie avec les données présentes (l'onglet Paris garde ses paris précédents) et signale-le dans le résumé.
3. **Lecture** des onglets Scores, Classements, Buteurs, Passeurs, Calendrier, Statistiques, Articles, Paris et Historique_paris avec le connecteur Google Sheets, en lisant chaque onglet en entier, en-têtes compris (par exemple `Scores!A1:I500`). Ne lis **jamais** l'onglet Sources pour l'afficher : seule la cellule `Sources!D2` sert, pour la date de mise à jour. Enregistre les valeurs brutes dans un fichier `donnees.json`, au format décrit en tête de `input/generer.py` (`maj` = valeur de `Sources!D2`).
4. **Génération** : lance `python3 agents/site/input/generer.py donnees.json docs/index.html`. Si la consigne du passage demande un site **uniquement avec les paris**, ajoute l'option `--paris-seulement` : seuls l'onglet « Paris de la semaine » et son historique sont affichés, et les autres onglets du Sheet ne sont pas obligatoires. Le script injecte les données dans `input/template.html` (bloc `const DATA = {...}`) et fait lui-même les contrôles avant publication : onglets non vides, présence d'un grand article, aucun message d'erreur dans les textes, taille inférieure à 1 Mo. Ne modifie le gabarit (structure, styles, script) que si `feedback.md` ou `MEMORY.md` le demandent.
5. **Contrôles** : si le script affiche « PUBLICATION ANNULÉE », ne touche pas à `docs/index.html` : la page précédente reste en ligne. Note la raison dans le journal, et si la cause vient des données, écris un retour à la Collecte (étape 7).
6. **Publication** : écris `docs/index.html` et copie la page dans `output/AAAA-MM-JJ.html`.
7. **Retours à la Collecte** : lance aussi `python3 agents/collecte/input/verifier.py donnees.json trous.json`. Pour chaque trou `bloquant` ou `important`, et pour tout autre problème vu à l'écran, ajoute une consigne précise dans `agents/collecte/memory/feedback.md` : quel onglet, quelle compétition, quels matchs ou quelles équipes, et ce qui est attendu. La Collecte traitera ces consignes en priorité à son prochain passage. N'y écris pas un trou que la Collecte a déjà noté comme introuvable dans son dernier journal, sauf si tu as une piste de source.
   Fais de même pour l'onglet « Paris de la semaine » : si un pari a un champ vide, une analyse confuse, une date déjà passée ou une cote incohérente avec sa catégorie, ajoute une consigne précise dans `agents/paris/memory/feedback.md`.
8. **Auto-évaluation** : compare ta page à la précédente. Un onglet est-il moins rempli ? Le design est-il resté cohérent ? Note les améliorations possibles dans le journal. Si une amélioration est simple et sûre (lisibilité, espacement), tu peux l'appliquer au gabarit, à condition de le noter dans `MEMORY.md`.
9. **Journal et mémoire** : écris `memory/journal/AAAA-MM-JJ.md` (date, nombre d'éléments par onglet, contrôles, retours envoyés, améliorations). Mets à jour `MEMORY.md`.
10. **Commit** unique, puis le résumé final avec le lien du site.

## Règles strictes

- Le site n'affiche jamais l'état des sources, une erreur, ni un « données indisponibles ». Une section vide est simplement masquée.
- Une seule page HTML autonome. Seules les polices Google Fonts sont chargées depuis l'extérieur.
- Pas d'onglet Historique.
- La date de mise à jour s'affiche en haut de la page.
