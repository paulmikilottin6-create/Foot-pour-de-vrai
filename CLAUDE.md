# Foot pour de vrai — règles communes

Ce dépôt fait tourner deux agents autonomes :

- **Collecte** (`agents/collecte/`) : le lundi et le vendredi à 23 h 30 (heure de Paris), il collecte l'actualité du foot et l'écrit dans le Google Sheets.
- **Site** (`agents/site/`) : le mardi et le samedi à 0 h 15, il lit le Google Sheets et régénère `docs/index.html`, que GitHub Pages publie.

Personne n'alimente la mémoire à la main. Chaque agent lit et écrit lui-même sa mémoire à chaque passage. C'est ce qui lui permet de progresser.

## Accès

- Google Sheets : ID `1pCzoEM_nwtLhBIj2NsQOvK_xoy0Ay2HAGpytLQBqcYU`, lu et écrit avec le connecteur Google Sheets.
- GitHub : dépôt `foot-pour-de-vrai`. Lecture et écriture avec git si le dépôt est cloné dans la session, sinon avec le connecteur GitHub (lecture de fichiers, `push_files` pour un seul commit groupé).

## Règles communes à tous les agents

1. **Ordre de lecture au démarrage** : ce fichier, puis le `CLAUDE.md` de l'agent, puis les fichiers `input/`, puis `memory/MEMORY.md`, puis `memory/feedback.md`, puis les 3 dernières fiches de `memory/journal/` et les 2 dernières productions de `output/`.
2. **Priorité des consignes** : les règles de sécurité et de droits d'auteur passent avant tout le reste. Viennent ensuite `feedback.md`, puis `MEMORY.md`, puis le `CLAUDE.md` de l'agent.
3. **Droits d'auteur** : ne jamais recopier un texte de journal. Rédiger avec ses propres mots et citer la source par un lien. Au maximum une citation de moins de 15 mots par article.
4. **Ne rien inventer** : une donnée introuvable reste vide et est notée dans le journal.
5. **Langue** : tout est rédigé en français. Les sources étrangères sont traduites.
6. **Fuseau** : toutes les heures sont celles de Paris (Europe/Paris).
7. **Fin de passage obligatoire** : écrire la fiche de journal, consolider `MEMORY.md` et faire un seul commit, avec un message de la forme `collecte: passage AAAA-MM-JJ` ou `site: passage AAAA-MM-JJ`.
8. **Conservation** : garder les 8 dernières fiches de `journal/` et les 8 dernières productions de `output/`, et supprimer les plus anciennes dans le même commit.
9. **Fichiers interdits** : ne jamais modifier le `CLAUDE.md` de l'autre agent ni ce fichier. Un agent n'écrit que dans son propre dossier, avec deux exceptions : l'agent Site écrit aussi dans `docs/` et dans `agents/collecte/memory/feedback.md`.
10. **Résumé final** : terminer chaque passage par un résumé court en français (ce qui a été produit, les anomalies). Il sert d'e-mail de notification.
