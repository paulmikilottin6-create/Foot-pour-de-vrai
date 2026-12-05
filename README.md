# Foot pour de vrai

Veille football automatisée par trois agents Claude autonomes.

- `agents/collecte/` : collecte le lundi et le vendredi à 23 h 30, puis écrit dans le Google Sheets.
- `agents/paris/` : choisit les paris de la semaine (foot et MMA), le lundi et le vendredi à 23 h 33, et les écrit dans le Google Sheets.
- `agents/site/` : génère le site le mardi et le samedi à 0 h 15, dans `docs/index.html`, publié par GitHub Pages.

Chaque agent a son `CLAUDE.md` (ses instructions), son dossier `input/` (sa configuration), son dossier `memory/` (sa mémoire, qu'il écrit lui-même) et son dossier `output/` (ses productions récentes).
