# Mémoire de l'agent Site

Fichier écrit et tenu à jour par l'agent lui-même. Il contient seulement les leçons durables et doit rester sous 150 lignes.

## Gabarit et design
- Gabarit v1 (2026-12-04), non modifié. Première mise en ligne manuelle le 2026-12-05 à 15 h 15 ; premier passage automatique publié le 2026-12-05 à 15 h 55.
- Onglet « Meilleurs passeurs » actif depuis le 2026-12-05. Sur mobile, les tableaux larges défilent dans leur cadre (pas de défilement de la page).
- Pistes en attente : barre d'onglets mobile (elle défile bien, mais aucun indice visuel de suite), taille du titre vedette sur ordinateur.
- Contrôle de rendu : Playwright, 1280 px et 390 px. La seule erreur console attendue est le chargement de Google Fonts (pas de réseau dans le bac à sable), elle n'est pas bloquante.

## Données
- Lire chaque onglet avec une plage large (`A1:Z500`) : certaines lignes ont moins de colonnes que l'en-tête (PL/LDC sans `heure_paris`) ; `generer.py` complète par des vides, sans erreur.
- Volumes de référence (2026-12-05) : Scores ~200, Classements 132, Buteurs ~68, Passeurs ~76, Calendrier ~66, Statistiques ~47, Articles 3. Une baisse forte est à signaler.
- Le mot « Sources » dans la page vient des liens de citation des articles : c'est voulu, ce n'est pas un état des sources.
- **Construire donnees.json sans recopie** : le journal de session `~/.claude/projects/<dossier>/<session>.jsonl` contient les réponses brutes du connecteur Sheets (`tool_result` commençant par `{"range"`). Les extraire avec un petit script Python, ce qui évite de recopier à la main ~60 000 tokens (méthode validée le 2026-12-05).
- Accès git : le dépôt est déjà cloné dans `/home/claude/foot-pour-de-vrai`, en HEAD détaché. Faire `git fetch origin main && git checkout -B main origin/main` avant de travailler. Le push a été refusé le 2026-12-05 à 0 h 16 : voir le journal pour le résultat du dernier essai.

## Retours envoyés à la Collecte
- 2026-12-05 (0 h 16) : heure_paris PL/LDC, `3.07`, buteurs des scores, colonne passes. Les 4 sont traités par la Collecte (vérifié à l'écran à 15 h 55).
- 2026-12-05 (15 h 55) : sources d'article non consultées (thisisanfield) ; formulation de l'enjeu du calendrier à harmoniser. À vérifier au prochain passage.
