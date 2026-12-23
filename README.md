# Cloud & Ops

## Football Scout Recommender

Een recommendation engine voor scouting en spelersrekrutering in het voetbal.

Kies een club, en de app helpt je scouten met vier tools. Elke tool is een
techniek uit het AI-vak, die we zelf in Python geprogrammeerd hebben:

| Tool | Wat | Techniek |
|---|---|---|
| **Shortlist** | Spelers die passen bij de formatie, de speelstijl, de omgeving en het budget van de club. Met de baseline ernaast ter vergelijking. | Gewogen rolscore, cosine similarity (les 8) |
| **Vervanger zoeken** | Wie lijkt het meest op speler X, maar is jonger of goedkoper? | KNN, k dichtste buren (les 5) |
| **Koopjesradar** | Spelers die meer waard zijn dan hun prijs | Neuraal netwerk (les 10) |
| **Transferplan** | De beste combinatie van spelers voor meerdere posities, binnen één budget | Genetisch algoritme (les 3) |

Daarbij:

- **Positie-advies:** een beslissingsboom (les 6) leert uit de eigenschappen op
  welke positie een speler past. Zoek je een vleugelverdediger, dan komen ook
  vleugelspelers met het profiel van een wingback mee.
- **AI-agent:** beschrijf in gewone taal wie je zoekt, bv. "een aanvallende
  middenvelder jonger dan 23, onder 5 miljoen, creatief, wij spelen 3-5-2". De
  agent kiest zelf de juiste tool en de filters (les 12). Een volgende vraag
  verfijnt de vorige.

## De app gebruiken

Er zijn twee manieren: online gebruiken of zelf op je eigen pc draaien.

| | Online | Lokaal op je pc |
|---|---|---|
| **Waarvoor** | De app gebruiken of tonen | Ontwikkelen en testen |
| **Wat je nodig hebt** | Alleen een browser | Git en Docker Desktop |
| **Dashboard** | <https://scout-frontend.yellowdune-90943d99.belgiumcentral.azurecontainerapps.io> | <http://localhost:8080> |
| **API-documentatie** | <https://scout-backend.yellowdune-90943d99.belgiumcentral.azurecontainerapps.io/docs> | <http://localhost:8000/docs> |
| **Waar het draait** | Azure Container Apps, regio Belgium Central | Twee Docker-containers op je pc |
| **Nieuwe versie** | Automatisch na een push naar `main` (zie [CI/CD](#cicd)) | Zelf opnieuw starten met `docker compose up --build` |

Het dashboard kiest zelf welke API het gebruikt. Open je het op je eigen pc
(`localhost`), dan vraagt het de spelers op bij de lokale backend op poort 8000.
Open je het online, dan bij de backend op Azure. Dat staat in `API_URL`,
bovenaan de JavaScript in `frontend/index.html`.

### Online

Open de link van het dashboard hierboven, er hoeft niets geïnstalleerd te
worden.

Als niemand de app gebruikt, staan de containers op Azure uit (zie
[Kosten](#kosten)). Het eerste bezoek kan daardoor tot een minuut duren: Azure
start dan eerst de containers. Daarna gaat alles snel.

### Lokaal met Docker

Start Docker Desktop en voer dan uit:

```sh
git clone https://github.com/ChaybonV/Cloud-Ops.git
cd Cloud-Ops
docker compose up --build
```

De eerste keer duurt dat ongeveer een halve minuut. Open daarna
<http://localhost:8080>.

Stoppen doe je met `Ctrl+C`, of met `docker compose down` in een andere
terminal.

### Lokaal zonder Docker

Voor het ontwikkelen kan je de twee delen ook rechtstreeks starten, met
Python 3.11 of hoger, elk in een eigen terminal. Het zijn dezelfde commando's
als in de containers.

Backend, in de map `backend`:

```sh
pip install -r requirements.txt
uvicorn app.main:app --reload
```

De backend leest dan zelf de instellingen uit `.env` in de hoofdmap.

Frontend, in de map `frontend`:

```sh
python -m http.server 8080
```

### Instellingen (alleen lokaal)

De instellingen voor je eigen pc staan in een bestand `.env` in de hoofdmap.
Dat bestand staat in `.gitignore` en komt dus nooit op GitHub. Daarom is het
ook de plek voor geheime sleutels.

Zonder `.env` werkt de app ook: `docker-compose.yml` gebruikt dan de
standaardwaarden. Alleen de AI-agent werkt niet zonder sleutel; het dashboard
zegt dat dan. Maak zelf een `.env` aan om iets in te stellen:

| Instelling | Betekenis | Standaard |
|---|---|---|
| `FRONTEND_PORT` | De poort op je pc waarop het dashboard bereikbaar is | `8080` |
| `AI_API_KEY` | **Geheim.** De sleutel voor het taalmodel van de agent (Google Gemini). Gratis aan te maken in [Google AI Studio](https://aistudio.google.com) → API keys, zonder betaalgegevens. | leeg (agent uit) |
| `AI_ENDPOINT` | Het adres van het taalmodel | `https://generativelanguage.googleapis.com/v1beta/openai/` |
| `AI_MODEL` | Het model | `gemini-3.5-flash-lite` |

Voorbeeld van een `.env`:

```
FRONTEND_PORT=8080
AI_API_KEY=plak-hier-je-sleutel
```

Online gebruikt de app geen `.env`:

- De sleutel van de agent staat als **secret** in de Container App
  `scout-backend` op Azure (`ai-api-key`), en de omgevingsvariabele
  `AI_API_KEY` verwijst ernaar.
- Wat de pipeline nodig heeft om naar Azure te deployen, staat in de secrets
  van de GitHub-repository (zie [CI/CD](#cicd)).

### Tests

De tests draaien automatisch bij elke push (zie [CI/CD](#cicd)). Lokaal voer
je ze uit in de map `backend`:

```sh
python -m pytest
```

## API

| Endpoint | Wat |
|---|---|
| `GET /api/recommendations` | De shortlist: de baseline, of gepersonaliseerd als je een club meegeeft |
| `GET /api/players/search?q=barella` | Spelers zoeken op naam (voor "vervanger zoeken") |
| `GET /api/replacements?player_id=tm-255942&k=5` | KNN: de k spelers die het meest op deze speler lijken. Optioneel `max_age`, `max_market_value`, `min_minutes`. |
| `GET /api/bargains?club=Union Saint-Gilloise` | Koopjesradar: spelers die het neurale netwerk minstens 1,5 keer meer waard schat. Optioneel `position`, `max_age`, `max_market_value`, `min_minutes` (standaard 900). |
| `GET /api/transfer-plan?club=...&positions=FB,AM,ST&budget=12000000` | Genetisch algoritme: één speler per positie (hoogstens 4), samen binnen het budget. Zonder `budget`: het clubbudget maal het aantal posities. Optioneel `max_age`. |
| `POST /api/agent` | Een vraag in gewone taal voor de AI-agent |
| `GET /api/options` | De keuzes voor de filters: posities, competities, clubs, eigenschappen, of de agent beschikbaar is, en hoe goed de modellen scoren |

### `GET /api/recommendations`

Alle parameters zijn optioneel:

| Parameter | Betekenis |
|---|---|
| `position` | `GK`, `CB`, `FB`, `DM`, `CM`, `AM`, `W` of `ST` |
| `league` | Naam van de competitie, bv. `Jupiler Pro League` |
| `max_age` | Maximale leeftijd (15 tot 50) |
| `max_market_value` | Maximale marktwaarde in euro |
| `min_minutes` | Minimum aantal gespeelde minuten dit seizoen |
| `limit` | Aantal aanbevelingen, 1 tot 50 (standaard 10) |
| `club` | Met een club: gepersonaliseerd voor die club, bv. `Union Saint-Gilloise` |
| `focus` | Alleen met `club`: eigenschappen die extra meetellen, met komma's, bv. `vision,dribbling` |
| `formation` | Alleen met `club`: een eigen formatie in plaats van die uit de data, bv. `3-5-2` |
| `use_budget` | Alleen met `club`: zonder `max_market_value` het budget van de club gebruiken (standaard `true`) |

Baseline: aanvallende middenvelders van hoogstens 23 jaar en 5 miljoen euro.

```
GET /api/recommendations?position=AM&max_age=23&max_market_value=5000000
```

Dezelfde vraag, gepersonaliseerd voor Union, met extra gewicht op spelinzicht:

```
GET /api/recommendations?position=AM&max_age=23&max_market_value=5000000&club=Union Saint-Gilloise&focus=vision
```

Een gepersonaliseerd antwoord bevat per speler ook `score_parts` (de drie
onderdelen van de score), `baseline_rank` (zijn plaats in de baseline),
`advised_position` (beslissingsboom) en `estimated_value` (neuraal netwerk).

### `POST /api/agent`

```json
{
  "message": "Een aanvallende middenvelder jonger dan 23, onder 5 miljoen, creatief. Wij spelen 3-5-2.",
  "history": [],
  "filters": { "club": "Union Saint-Gilloise" }
}
```

- `history`: de vorige vragen en antwoorden, zodat de agent kan verfijnen.
- `filters`: de filters die nu op het dashboard staan.

Het antwoord bevat `reply` (de uitleg van de agent), `tool` en `arguments`
(de tool en de argumenten die hij koos) en `steps` (wat hij deed: Sense, Plan,
Act, Learn). Zonder `AI_API_KEY` geeft dit endpoint `503`.

## Baseline

Elke speler heeft individuele eigenschappen met een waarde van 0 tot 100,
zoals tackles, spelinzicht of afwerken. Per positie legt een **rolprofiel**
vast welke eigenschappen tellen en hoe zwaar (zie
[backend/app/recommender.py](backend/app/recommender.py)). De **rolscore** is het gewogen
gemiddelde van die eigenschappen.

Voorbeeld voor een spits:

| Eigenschap | Gewicht |
|---|---|
| Afwerken | 0,30 |
| Positiespel in de aanval | 0,20 |
| Snelheid | 0,15 |
| Kalmte aan de bal | 0,15 |
| Koppen | 0,10 |
| Balcontrole | 0,10 |

De baseline filtert de spelers en rangschikt ze op rolscore. Het antwoord
bevat per speler een `score_breakdown` die toont hoe de score is opgebouwd.

De rolprofielen zijn voor elke club gelijk. Ze houden geen rekening met de
speelstijl of de noden van een club; dat voegt de gepersonaliseerde versie toe.

## Personalisatie

Zie [backend/app/personalisation.py](backend/app/personalisation.py). Met een
club krijgt elke speler een score die uit drie delen bestaat:

| Onderdeel | Gewicht | Wat |
|---|---|---|
| Tactiek | 70% | De rolscore, met gewichten die passen bij de formatie van de club. Bij drie centrale verdedigers (bv. 3-4-1-2) tellen bij de flankspelers uithouding en voorzetten zwaarder, bij twee spitsen tellen kracht en samenspel zwaarder. Met `focus` krijgen gekozen eigenschappen extra gewicht. |
| Speelstijl | 20% | **Cosine similarity**, zoals bij de recommenders in het AI-vak (les 8). Per speler: waarin is hij sterker of zwakker dan een gemiddelde speler op zijn positie, en daarna gecentreerd op zijn eigen gemiddelde. Zo blijft alleen de **vorm** van zijn profiel over, niet zijn niveau. Dat vergelijken we met dezelfde vorm bij de spelers die de club nu op die positie heeft. Zelfde richting = past bij de stijl van de club. |
| Omgeving | 10% | 100 als de speler al in de competitie van de club speelde (sinds 2012), 60 als hij uit hetzelfde land komt, anders 30. Een nieuwe omgeving is een risico, geen uitsluiting. |

De drie onderdelen zijn elk een score van 0 tot 100, en de gewichten gaan over
die scores. Hoe zwaar een onderdeel echt doorweegt in de rangschikking, hangt
ook af van hoe ver de scores uit elkaar liggen. Gemeten bij Union, Juventus en
Club Brugge:

| Onderdeel | Gewicht | Spreiding bij de kandidaten | Echte invloed op de rangschikking |
|---|---|---|---|
| Tactiek | 70% | klein: meestal tussen 70 en 85 | ± 35-40% |
| Speelstijl | 20% | groot: ± 30 tot 95 | ± 35-40% |
| Omgeving | 10% | groot: 30, 60 of 100 | ± 25% |

Tactiek bepaalt dus vooral wie goed genoeg is tussen spelers van een
vergelijkbaar niveau geven stijl en omgeving de doorslag. Dat is bewust zo
gelaten. Als test hebben we de drie scores eerst herschaald (min-max) zodat
tactiek echt 70% weegt. Dan kwamen opnieuw oudere wereldtoppers bovenaan (bv.
Lewandowski als spits voor Union, Van Dijk als centrale verdediger voor Club
Brugge) in plaats van spelers die bij de club passen.

- **Formatie:** de formatie die de club dit seizoen het vaakst speelde (bv.
  Union 3-4-1-2, Club Brugge 4-2-3-1, Juventus 3-4-2-1).
- **Budget:** zonder maximale marktwaarde gebruiken we het gemiddelde van de
  vijf duurste spelers van de club (Union ± €16 mln, Juventus ± €43 mln). Een
  club koopt zelden iemand die duurder is dan haar eigen sterkhouders.
- **Positie-advies:** zoek je op positie, dan komen ook spelers mee die
  volgens de beslissingsboom op die positie passen (zie hieronder).
- Spelers van de club zelf worden nooit aangeraden.

Zo krijgen twee clubs met dezelfde filters een andere lijst, en toont het
dashboard naast elke gepersonaliseerde speler op welke plaats hij in de
baseline stond. Voorbeeld, vleugelverdedigers: de baseline geeft Hakimi
(€80 mln), Nuno Mendes en Alexander-Arnold; voor Union komt Joris Kayembe
(Genk, €2 mln) bovenaan, en voor Juventus Miguel Gutiérrez (Napoli, €22 mln).

## AI-modellen uit het AI-vak

Alle modellen zijn zelf geprogrammeerd in Python, met dezelfde stappen als in
de lessen. Er wordt geen machine-learning-bibliotheek gebruikt.

| Model | Bestand | Wat | Hoe goed |
|---|---|---|---|
| **KNN** (les 5) | [knn.py](backend/app/knn.py) | Vervanger zoeken. De eigenschappen schalen naar 0..1 (min-max), de euclidische afstand berekenen, sorteren en de k dichtste nemen. De gelijkenis is 100% min de afstand gedeeld door de grootst mogelijke afstand. | Bv. vervangers voor Barella (≤ 25 jaar, ≤ €20 mln): Sučić, Reitz, Moriba, Oroz |
| **Beslissingsboom** (les 6) | [position_tree.py](backend/app/position_tree.py) | Positie-advies. De boom leert uit 17 eigenschappen de positie van een veldspeler, met Gini en de beste split, hoogstens 5 vragen diep. Eerste vraag: "tackles ≤ 54,5?" | **68,5%** juist op spelers die hij nooit zag (gokken: ± 14%) |
| **Neuraal netwerk** (les 10, een neuron = les 7) | [value_model.py](backend/app/value_model.py) | Koopjesradar. 5 inputs (rolscore, leeftijd, minuten, productie, niveau van de competitie) → 6 verborgen neuronen → 1 output, sigmoid, getraind met backpropagation. Het netwerk leert de log10 van de marktwaarde. | Gemiddeld een factor **1,67** naast de echte waarde (gokken: factor 3,76) |
| **Genetisch algoritme** (les 3) | [transfer_plan.py](backend/app/transfer_plan.py) | Transferplan. Chromosoom = één kandidaat per positie. Fitness = som van de scores, lager als het plan over budget gaat. Roulette-selectie, crossover, mutatie en elitisme, 60 generaties. | Altijd binnen het budget; het dashboard toont de fitness per generatie |

De boom en het netwerk worden één keer getraind met
`scripts/train_models.py` en bewaard in `data/models.json`. Zo hoeft de app
bij het opstarten (bv. na een cold start op Azure) niet opnieuw te trainen. Het
script meet eerst eerlijk: trainen op 80% van de spelers, testen op de 20%
die het model nooit zag.

## AI-agent

Zie [backend/app/agent.py](backend/app/agent.py). De agent werkt zoals in het
AI-vak (les 12):

1. **Sense:** hij leest de vraag, samen met de filters die nu op het dashboard
   staan en de vorige vragen.
2. **Plan:** het taalmodel **kiest een van de vier tools** (`zoek_spelers`,
   `zoek_vervanger`, `zoek_koopjes`, `maak_transferplan`) en vult de argumenten
   in als JSON (**function calling**), bv. `{"position": "AM", "max_age": 22,
   "focus": ["vision", "short_passing", "dribbling"], "formation": "3-5-2"}`.
   Het model voert zelf niets uit.
3. **Act:** onze code voert de tool uit (de modellen hierboven) en geeft het
   resultaat terug aan het model.
4. **Learn:** 0 resultaten of een ongeldig argument? Dan past het model zijn
   plan aan (bv. een filter versoepelen) en probeert opnieuw, hoogstens 4 keer.

Daarna legt het model in een paar zinnen uit wat het deed. Het dashboard opent
de tab van de gekozen tool en zet de argumenten in de velden, zodat je ziet
wat de agent deed en zelf kan bijsturen. Het antwoord gaat altijd over de lijst
die het dashboard toont: zodra een tool iets vindt stopt het zoeken en de
nummer 1 van die lijst staat altijd in het antwoord.

| Vraag | Tool die de agent kiest |
|---|---|
| "Aanvallende middenvelder jonger dan 23, onder 5 miljoen, creatief. Wij spelen 3-5-2." | `zoek_spelers` |
| "Wie lijkt op Barella, maar is jonger dan 25?" | `zoek_vervanger` |
| "Zoek ondergewaardeerde spitsen voor ons." | `zoek_koopjes` |
| "Een vleugelverdediger, een aanvallende middenvelder en een spits voor samen 12 miljoen." | `maak_transferplan` |

Het denkwerk van de scouting (scores, KNN, netwerk, boom, algoritme) is onze
eigen code. Het taalmodel vertaalt alleen de vraag naar een tool en legt het
resultaat uit.

Het taalmodel is **Google Gemini** (`gemini-3.5-flash-lite`, gratis plan). De
code gebruikt het `openai`-pakket, want Gemini begrijpt hetzelfde formaat. Een
ander taalmodel gebruiken vraagt dus alleen andere waarden voor `AI_ENDPOINT`,
`AI_MODEL` en `AI_API_KEY`.

## Structuur

De app bestaat uit twee containers, die `docker-compose.yml` samen start:

| Container | Wat | Poort |
|---|---|---|
| `backend` | De API in Python (FastAPI), met de dataset en de AI-agent. Zie `backend/Dockerfile`. | 8000 |
| `frontend` | Het dashboard. De ingebouwde webserver van Python serveert de HTML, CSS en JavaScript. Zie `frontend/Dockerfile`. | 8080 |

De gebruiker opent alleen het dashboard. Het dashboard haalt de aanbevelingen
op bij de API (het adres staat in `API_URL`, bovenaan de JavaScript in `frontend/index.html`).
Omdat de twee op een ander adres draaien, laat de API dat uitdrukkelijk toe
met CORS (zie `backend/app/main.py`).

```
.github/workflows/
  ci.yml               CI/CD: tests en images bij elke push, deploy naar Azure bij main
backend/
  app/
    players.py         data: de spelers, de clubs en de getrainde modellen inladen
    recommender.py     baseline: posities, rolprofielen, rolscore, filteren en rangschikken
    personalisation.py personalisatie per club: formatie, speelstijl (cosine), omgeving, budget
    knn.py             vervanger zoeken: k dichtste buren (les 5)
    position_tree.py   positie-advies: beslissingsboom (les 6)
    value_model.py     koopjesradar: neuraal netwerk (les 10)
    transfer_plan.py   transferplan: genetisch algoritme (les 3)
    agent.py           AI-agent: kiest een tool met function calling (Gemini), Sense-Plan-Act-Learn
    main.py            API: de endpoints (FastAPI)
  data/players.json    dataset: één speler per regel, daarna de clubs
  data/models.json     de getrainde beslissingsboom en het neurale netwerk
  data/bronnen/        bronbestanden voor het script (niet op GitHub)
  scripts/
    build_dataset.py   bouwt data/players.json opnieuw op
    train_models.py    traint de boom en het netwerk en bewaart ze in data/models.json
  tests/test_app.py    tests van de baseline, de personalisatie, de API, de modellen en de agent
  Dockerfile           bouwt de backend-container
  .dockerignore        wat niet in de backend-container moet
  requirements.txt     Python-pakketten die de backend nodig heeft
frontend/
  index.html           het dashboard: HTML met de JavaScript erin
  styles.css           de opmaak
  Dockerfile           bouwt de frontend-container
docs/LOGBOEK-PORTFOLIO.md
docker-compose.yml     start beide containers
.env                   instellingen en geheime sleutels (niet op GitHub)
```

## CI/CD

GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) heeft
twee jobs:

| Job | Wanneer | Wat |
|---|---|---|
| `test-en-build` | Bij elke push, op elke branch | De tests van de backend uitvoeren, beide Docker-images bouwen en opslaan in GitHub Container Registry |
| `deploy` | Alleen bij een push naar `main`, en alleen als `test-en-build` geslaagd is | Inloggen bij Azure en beide Container Apps het nieuwe image geven |

Falen de tests, dan wordt er niets gedeployd en blijft de vorige versie online.

De pipeline logt bij Azure in zonder wachtwoord: Azure vertrouwt alleen pushes
naar `main` van deze repository (een "federatieve referentie" op de beheerde
identiteit `id-github-deploy`). De drie ID's die daarvoor nodig zijn, staan in
de GitHub-secrets van de repository, niet in de code.

Het resultaat staat op GitHub onder het tabblad **Actions**.

## Architectuur op Azure

```
Ontwikkelaar ──push──► GitHub (code)
                          │
                          ▼
                   GitHub Actions
                   1. tests
                   2. images bouwen ──► GitHub Container Registry (ghcr.io)
                   3. deploy (main) ──► Azure
                                          │
   Azure, regio Belgium Central           ▼
   Resourcegroep rg-football-scout
   └── Container Apps-omgeving scout-env
       ├── scout-frontend  (dashboard, poort 8080)
       └── scout-backend   (API, poort 8000, secret ai-api-key) ──► Google Gemini
                                                                   (taalmodel van de agent)

Gebruiker ──► scout-frontend ──► browser laadt het dashboard
          └─────────────────────► browser vraagt de spelers op bij scout-backend,
                                  en stuurt vragen voor de agent naar scout-backend
```

De browser praat nooit rechtstreeks met Gemini: alleen de backend kent de
sleutel.

| Onderdeel | Wat |
|---|---|
| Resourcegroep `rg-football-scout` | De "map" met alles van dit project |
| Container Apps-omgeving `scout-env` | De gedeelde omgeving waarin de twee containers draaien |
| Container App `scout-frontend` | Het dashboard, publiek bereikbaar via HTTPS |
| Container App `scout-backend` | De API, publiek bereikbaar via HTTPS (CORS staat open voor het dashboard). De sleutel van de agent staat er als secret. |
| Beheerde identiteit `id-github-deploy` | Het account waarmee de pipeline deployt; heeft alleen de rol Inzender op de resourcegroep |
| GitHub Container Registry | Bewaart de Docker-images; de Container Apps halen ze daar op |
| Google Gemini (buiten Azure) | Het taalmodel van de AI-agent. Azure for Students krijgt geen quotum voor taalmodellen in Azure AI Foundry (0 tokens per minuut voor elk model). |

## Kosten

- **Azure for Students:** 100 dollar tegoed, zonder kredietkaart. Is het tegoed
  op, dan wordt het abonnement uitgeschakeld in plaats van dat er iets
  aangerekend wordt.
- **Azure Container Apps (verbruiksplan):** elke maand gratis 180.000
  vCPU-seconden, 360.000 GiB-seconden en 2 miljoen verzoeken. Elke container
  gebruikt 0,25 CPU en 0,5 GiB en schaalt naar nul als niemand de app gebruikt.
  Voor dit project blijft het verbruik daardoor binnen het gratis tegoed.
- **Logboeken** worden niet opgeslagen (geen Log Analytics), want dat kost geld
  per GB.
- **GitHub Container Registry:** gratis voor publieke images.
- **Budgetalert:** budget van 5 euro per maand op het abonnement, met een
  e-mail bij 50%, 80% en 100% van de werkelijke kosten.
- **Google Gemini (AI-agent):** gratis plan, zonder betaalgegevens. Google kan
  dus niets aanrekenen: wie over de gratis limiet gaat, krijgt een foutmelding
  (429) en het dashboard vraagt even te wachten. De baseline en de
  personalisatie werken altijd, want die zijn onze eigen code.

## Data

`backend/data/players.json` bevat 4.244 spelers uit 13 Europese competities, seizoen
2025/2026: Premier League, La Liga, Serie A, Bundesliga, Ligue 1, Eredivisie,
Liga Portugal, Jupiler Pro League, Süper Lig en de hoogste afdelingen van
Schotland, Denemarken, Griekenland en Oekraïne.

| Gegevens | Bron |
|---|---|
| Eigenschappen per speler (0-100) | EA Sports FC 26, via [Kaggle](https://www.kaggle.com/datasets/talhademirezen/fc-26-player-stats) |
| Marktwaarde, leeftijd, club, minuten, doelpunten, assists | Transfermarkt, via [dcaribou/transfermarkt-datasets](https://github.com/dcaribou/transfermarkt-datasets) |
| Competities waarin een speler vroeger speelde (sinds 2012), formatie per club | Transfermarkt (wedstrijden), zelfde bron |

De eigenschappen zijn inschattingen van EA Sports, geen gemeten
wedstrijdstatistieken. Ze zijn gekozen omdat ze elke speler individueel
beoordelen op elke positie, gratis en actuele wedstrijdstatistieken met
verdedigende cijfers zijn niet beschikbaar voor het publiek.

De twee bronnen worden gekoppeld op naam en leeftijd. Dat lukt voor 4.244 van
de 5.855 spelers. Wie in de twee bronnen anders gespeld is (bv. Vinicius
Junior) ontbreekt.

### De dataset opnieuw opbouwen

Dat is alleen nodig als je de data wil aanpassen. De app gebruikt gewoon
`players.json`. Het script heeft deze bronbestanden nodig in
`backend/data/bronnen/` (samen 60 MB, daarom staan ze niet op GitHub):

| Bestand | Waar te halen |
|---|---|
| `ea_fc_26_players.csv` | Uit de zip op [Kaggle](https://www.kaggle.com/datasets/talhademirezen/fc-26-player-stats) (`fc_26_players_stats.csv`, hernoemd) |
| `transfermarkt_players.csv.gz` | [players.csv.gz](https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/players.csv.gz) |
| `transfermarkt_appearances.csv.gz` | [appearances.csv.gz](https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/appearances.csv.gz) |
| `transfermarkt_games.csv.gz` | [games.csv.gz](https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/games.csv.gz) |

Het script is een ETL in drie stappen (Extract, Transform, Load) met pandas.
Daarna, in de map `backend`:

```sh
pip install pandas
python scripts/build_dataset.py
python scripts/train_models.py
```

Het tweede script traint de beslissingsboom en het neurale netwerk opnieuw op
de nieuwe data (± 15 seconden) en toont hoe goed ze scoren op de testset.
