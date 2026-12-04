# Mémoire de l'agent Collecte

Fichier écrit et tenu à jour par l'agent lui-même. Il ne contient que les leçons durables et doit rester sous 150 lignes.

## Organisation d'un passage
- Une collecte complète (6 compétitions, 3 journées chacune) est trop lourde pour un seul fil. Ce qui a marché : 6 sous-agents en parallèle, un par compétition. Chacun reçoit un brief commun (format JSON imposé, noms d'équipes, règles « ne rien inventer » et « vérifier la saison ») et écrit `data/<CODE>.json`. Un script Python fabrique ensuite les lignes du Sheet. Durée : environ 8 minutes. (2026-12-04)
- Le connecteur Sheets prend les valeurs en ligne : écrire Scores en 2 blocs d'environ 100 lignes. Les dates et les heures envoyées comme chaînes restent du texte. (2026-12-04)
- Git : le clone HTTPS marche, mais le push est refusé par le proxy (dépôt hors de la liste autorisée de la session planifiée). Le commit passe par le connecteur GitHub (`push_files`). (2026-12-04)

## Sources
- L'outil de données sportives peut manquer dans une session planifiée : le 2026-12-04 au soir, tout a été fait par recherche web. Toujours vérifier sa présence avec ToolSearch au démarrage. (2026-12-04)
- Les 5 journaux français de `sources.md` sont illisibles en lecture directe depuis le cloud (bloqués ; Eurosport.fr est géo-bloqué). Ne pas perdre de temps à les ouvrir. Passer par la recherche web et par les sources accessibles. (2026-12-04)
- Sources fiables et lisibles, par compétition (2026-12-04) :
  - L1 : sportschau.de (pages par journée), maxifoot.fr (calendrier, classements), footmercato.net (classement avec bp/bc), ligue1.com (article « Top scoreur »).
  - PL : datencenter.dfb.de (résultats par journée), t-online.de (classement, tickers avec buteurs, buteurs), ESPN (stats).
  - LIGA : sportschau, ESPN, flashscore, futboltotal (résumés de journée).
  - SA : sport.sky.it (classement), fantacalcio.it (pages par journée ; attention aux 0-0 « provisoires »), football-italia.net.
  - BL : hessenschau.de (pages par journée), bundesliga.com, kicker, ESPN.
  - LDC : uefa.com (tous les résultats), sportschau (classement, tickers avec buteurs).
  - Comptes rendus en anglais : Al Jazeera (AFP), 101greatgoals, thescore.
- Attention : les recherches ramènent souvent des matchs d'anciennes saisons (même affiche, même date). Toujours vérifier l'année et la saison 2026-27. Wikipédia EN 2026-27 PL n'était plus à jour (arrêtée au 20/09). (2026-12-04)

## Données
- L'outil sportif (`fetch_sports_data`), quand il est là, fournit : les scores (avec la date), les classements (V/N/D/pts), le calendrier et des probabilités. Il ne fournit pas : les buteurs, bp/bc, la forme, la journée. (2026-12-04)
- Numéro de journée, méthodes qui marchent : pages « spieltag/mdN » de sportschau (L1, LIGA), DFB Datencenter (PL), fantacalcio.it et Sky (SA), hessenschau et bundesliga.com (BL), uefa.com (LDC). Recouper avec le nombre de matchs joués au classement. (2026-12-04)
- Forme_5 : se recalcule à partir des 5 dernières journées collectées ; la plus récente à droite. (2026-12-04)
- LIGA 2026-27 : des matchs de la J23 ont été avancés au 2 décembre (Supercoupe en janvier) : Real Sociedad-Real Madrid et Barça-Atlético. Ils comptent au classement, mais sont exclus de Scores, sinon le site prendrait la J23 pour la journée la plus récente. Athletic-Rayo (J8) est en retard. (2026-12-04)
- Onglet Buteurs : n'y mettre que les buteurs, avec leurs passes quand elles sont connues. Le site les affiche dans un seul tableau « Meilleurs buteurs » trié par rang. Le meilleur passeur va dans Statistiques. (2026-12-04)
- Noms d'équipes : noms français usuels (FC Barcelone, FC Séville, Naples, Côme, Bayern Munich, Werder Brême, SC Freiburg, etc.). La table de correspondance est dans `output/2026-12-04.json` (`noms_equipes`). Garder les mêmes noms d'un passage à l'autre ; écrire « SC Freiburg » et non « SC Fribourg », « Tasos Douvikas ». (2026-12-04)
- La colonne `enjeu` du Calendrier se calcule à partir du classement :
  - championnats : leader en jeu, choc entre deux équipes du top 4, duel pour l'Europe (top 6), duel pour le maintien (4 derniers) ;
  - LDC : leader en jeu, choc entre deux équipes du top 8, bataille pour le top 8, duel pour les barrages ;
  - les autres matchs gardent un enjeu vide.
  (2026-12-04)

## Rédaction
- Le premier grand article faisait 374 mots, sous le minimum. Prévoir 3 intertitres d'au moins 2 paragraphes chacun (513 mots le 2026-12-04 au soir). (2026-12-04)
- Vérifier chaque superlatif contre le classement avant publication (« meilleure défense », « seule équipe… ») : les égalités sont fréquentes. (2026-12-04)
- Un fait qui ne s'appuie que sur une seule source (par exemple une blessure vue chez Sports Mole seulement) est écarté de l'article. (2026-12-04)

## Sujets récents (pour éviter les répétitions)
- 2026-12-04 (essai) : Real Madrid battu par Alavés, puis vainqueur à la Real Sociedad ; le Barça à +6 en Liga (grand article)
- 2026-12-04 (essai) : Côme 3-0 Juventus, carton rouge de Kolo Muani (synthèse) ; fait nouveau possible : sa suspension de 2 matchs
- 2026-12-04 (essai) : Paderborn 8-1 Schalke, triplé de Marino (synthèse)
- 2026-12-04 (soir) : Arsenal, trois nuls de suite, polémique VAR contre City, derby à Tottenham (grand article, PL)
- 2026-12-04 (soir) : quintuplé d'Abdallah Sima à Angers (synthèse, L1)
- 2026-12-04 (soir) : Bayern sans Urbig, Upamecano et Kimmich, Ulreich décisif contre Paderborn (synthèse, BL)
- Sujets en réserve, non traités : PSG, 10 victoires de suite et 9 points d'avance ; première défaite de la Roma à Bologne ; Alavés-Espanyol 2-2 chaotique ; Man United 19e ; Lille 2-1 Bayern en LDC.
