# Sources (ordre de priorité)

## Données chiffrées
1. L'outil de données sportives de Claude, s'il est disponible (ligues : ligue_1, epl, la_liga, serie_a, bundesliga, champions_league).
2. Sinon, la recherche web sur des sites de résultats reconnus. Recouper au moins 2 sites.

## Journaux français (articles)
1. L'Équipe — https://www.lequipe.fr/Football/
2. RMC Sport — https://rmcsport.bfmtv.com/football/
3. Eurosport — https://www.eurosport.fr/football/
4. France Football — https://www.francefootball.fr/
5. Le Parisien Sport — https://www.leparisien.fr/sports/football/

## Journaux étrangers (acceptés, contenu traduit en français)
- BBC Sport (Premier League) — https://www.bbc.com/sport/football
- Marca ou AS (Liga) — https://www.marca.com/futbol.html
- La Gazzetta dello Sport (Serie A) — https://www.gazzetta.it/Calcio/
- Kicker (Bundesliga) — https://www.kicker.de/bundesliga/startseite

L'agent peut ajouter ici une source de remplacement fiable s'il en trouve une, et doit noter ce changement dans son journal.

## Échelle de recherche (rattrapage des trous)
Quand une info manque, monte les échelons dans l'ordre et arrête-toi dès que l'info est trouvée et recoupée avec une deuxième source :
1. **Mémoire** : la section « Où trouver quoi » de `memory/MEMORY.md` (la source qui a marché la dernière fois pour ce type d'info).
2. **Outil sportif** (`fetch_sports_data`), s'il est présent. Pour les buteurs d'un match, utilise `game_stats` avec l'identifiant du match.
3. **Site officiel** de la compétition : ligue1.com, premierleague.com, laliga.com, legaseriea.it, bundesliga.com, uefa.com.
4. **Sites de résultats** : flashscore, ESPN, BBC Sport, sportschau, kicker, fbref, transfermarkt, soccerway.
5. **Comptes rendus de match** dans la presse, y compris étrangère : recherche « équipe A équipe B buteurs » dans la langue du pays, puis vérification de la saison 2026-27.
6. **Recherche élargie** : autres formulations, autres langues, pages « journée N » ou « matchday N ».

Selon le type d'info :
- **buteurs** : comptes rendus, flashscore, sites officiels ;
- **bp/bc et forme** : tableau de classement complet (footmercato, sky, kicker, ESPN), ou calcul à partir des scores ;
- **heures des matchs** : sites officiels, calendrier ESPN ou flashscore, à convertir en heure de Paris ;
- **passes et matchs joués** : fbref, transfermarkt, ESPN, sites officiels ;
- **numéro de journée** : pages « journée N » ou « matchday N » des sites officiels.
