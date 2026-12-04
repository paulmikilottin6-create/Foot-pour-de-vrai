# Mémoire de l'agent Site

Fichier écrit et tenu à jour par l'agent lui-même. Il contient seulement les leçons durables et doit rester sous 150 lignes.

## Gabarit et design
- Gabarit v1 (2026-12-04), non modifié. Rendu validé à 1280 px et 390 px le 2026-12-05, mais page pas encore publiée (push refusé).
- Pistes en attente : barre d'onglets mobile (indiquer qu'elle défile), taille du titre vedette sur ordinateur.

## Données
- Lire chaque onglet avec une plage large (`A1:Z500`) : certaines lignes ont moins de colonnes que l'en-tête (PL/LDC sans `heure_paris`) ; `generer.py` complète par des vides, sans erreur.
- Volumes de référence (2026-12-05) : Scores ~200, Classements 132, Buteurs ~67, Calendrier ~66, Statistiques ~46, Articles 3. Une baisse forte est à signaler.
- Le mot « Sources » dans la page vient des liens de citation des articles : c'est voulu, ce n'est pas un état des sources.
- Le clone git marche mais le push est refusé (2026-12-05) : la page (~114 Ko) est trop lourde pour `push_files` recopié à la main. Sans accès git en écriture, ne pas publier la page, pousser seulement journal/mémoire/feedback par le connecteur et signaler le problème d'accès.

## Retours envoyés à la Collecte
- 2026-12-05 : heure_paris PL/LDC manquante ; `03.07` → `3.07` ; buteurs des scores incomplets ; colonne passes hétérogène. Vérifier au prochain passage s'ils sont traités.
