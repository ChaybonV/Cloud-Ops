# Portfolio en logboek

Project: Football Scout Recommender · Cloud & Ops 2026-2027

## 1. Het project in het kort

Een recommendation engine voor scouting en spelersrekrutering in het voetbal.
Een club geeft op welk type speler ze zoekt (positie, leeftijd, marktwaarde,
speelstijl en formatie) en krijgt een shortlist van spelers die passen, ook
in gewone taal via een AI-agent. Union Saint-Gilloise dient als
voorbeeldclub.

- Cloudplatform: Microsoft Azure
- Leerpad: Microsoft Certified: Azure Fundamentals (AZ-900)

## 2. Planning

| Milestone | Deadline | Wat moet er werken | Status |
|---|---|---|---|
| Voorstel | 30/09/2026 | Cloudplatform en onderwerp gekozen | Ingediend en goedgekeurd |
| 1. Lokale baseline | 16/10/2026 | App draait lokaal, baseline-recommender, endpoint, propere structuur | Ingediend, demo gegeven |
| 2. Containerisatie en CI | 13/11/2026 | Dockerfile per component, docker-compose, `.env` voor secrets, GitHub Actions bouwt bij elke push | Ingediend, demo gegeven |
| 3. Cloud deployment en CI/CD | 04/12/2026 | Publieke URL op Azure, push naar `main` deployt automatisch, kostenbeheer | Ingediend, demo gegeven |
| 4. Personalisatie en AI-agent | 18/12/2026 | Aanbevelingen per club, agent verfijnt op basis van input, vergelijking baseline tegenover gepersonaliseerd | Ingediend, demo gegeven |
| Eindpresentatie | Examenperiode | Presentatie voor de jury | Nog te doen |

## 3. Timesheet

Ingevuld per werkmoment in wat gepland was, wat er gebeurd is en hoeveel uren het
kostte.

| Datum | Gepland | Gedaan | Uren |
|---|---|---|---|
| 30/09/2026 | Voorstel indienen | Voorstel ingediend (Azure, scouting-recommender) | 20 minuten |
| 05/10/2026 | Repository opzetten | GitHub-repository aangemaakt met README | 10 minuten |
| 08/10/2026 | Eerste baseline | Eerste versie in Node.js: 12 voorbeeldspelers, rangschikking op doelpunten en assists per wedstrijd | 2 uren en 30 minuten |
| 11/10/2026 | Baseline afwerken | Overgestapt naar Python en FastAPI, echte data gezocht en gekoppeld, rolscore per positie, filters, tests, README, indeling in `backend/` en `frontend/` | 5 uren en 30 minuten |
| 15/10/2026 | Milestone 1 indienen | demo gegeven aan de docent | 20 minuten |
| 20/10/2026 | Start milestone 2: containers en CI | Branch `milestone-2`, een Dockerfile voor backend en frontend, `.dockerignore`, `docker-compose.yml`, `.env.example`, GitHub Actions-workflow, CORS in de backend, README aangepast | 6 uren en 15 minuten |
| 29/10/2026 | Milestone 2 afwerken | Alles nagekeken en enkele kleine aanpassingen, de volledige app gestart vanuit een lege map zonder `.env`, het dashboard getest in de browser. Code verder vereenvoudigd: het datascript is een ETL met pandas die de bronbestanden uit `data/bronnen/` leest, `recommend` geeft één dictionary terug, het dashboard leest de filters met `document.querySelector` | 2 uren en 30 minuten |
| 30/10/2026 | Milestone 2 afronden | Feedback op milestone 1 verwerkt (de code goed kunnen uitleggen). Laatste controle: de repo van GitHub gecloned en met één commando gestart, geen secrets in de repo. Uitleg over pytest en `assert` toegevoegd in de tests. Logboek aangevuld (wat moeilijk en vlot ging, reflectie). Minder bestanden: JavaScript in `index.html`, rolprofielen in `recommender.py`, tests in `test_app.py` | 2 uren |
| 13/11/2026 | Milestone 2 indienen | demo gegeven aan de docent | 20 minuten |
| 16/11/2026 | Start milestone 3: cloud deployment | Branch `milestone-3`. Gekozen voor Azure Container Apps (de twee containers ongewijzigd naar Azure, gratis maandelijks tegoed) met GitHub Container Registry voor de images. Azure for Students-account aangemaakt, resourcegroep `rg-football-scout` (West Europe), budget van €5 per maand met waarschuwingen bij 50, 80 en 100%. `.env` aangemaakt en `.env.example` verwijderd (feedback docent). Pipeline slaat de images op in GitHub Container Registry. Container Apps `scout-backend` en `scout-frontend` aangemaakt in Belgium Central (West Europe niet toegelaten). Beheerde identiteit `id-github-deploy` met federatieve referentie en rol Inzender, drie GitHub-secrets, deploy-job in de pipeline. Eerste automatische deploy bij de merge naar `main` geslaagd. README: publieke URL, architectuur en kosten, en het verschil tussen online en lokaal gebruiken | 4 uren en 20 minuten |
| 26/11/2026 | Leerpad AZ-900 | De drie leertrajecten van Azure Fundamentals (AZ-900) afgerond: twaalf modules, alle toetsen geslaagd. Transcript als bewijs in het logboek | 4 uren 30 minuten |
| 07/12/2026 | Milestone 3 indienen | demo gegeven aan de docent | 20 minuten |
| 07/12/2026 | Start milestone 4: personalisatie en AI-agent | Branch `milestone-4`. Dataset uitgebreid met de competities waarin elke speler speelde en de formatie per club. Personalisatie per club (tactiek volgens de formatie, speelstijl met cosine similarity, omgeving). Dashboard met clubkeuze en baseline naast gepersonaliseerd. Azure AI Foundry geprobeerd (geen quotum voor Azure for Students), daarna overgestapt naar Google Gemini. AI-agent met function calling en Sense-Plan-Act-Learn, sleutel in `.env` en als secret in Azure. Tests, README en logboek bijgewerkt | 2 uren en 5 minuten |
| 11/12/2026 | Milestone 4 verbeteren | De eerste versie overtuigde niet (Juventus kreeg Hakimi en andere wereldtoppers). Personalisatie verbeterd: speelstijl vergelijkt de vorm van het profiel, budget per club, zachtere omgevingsscore. Vier AI-modellen uit het AI-vak toegevoegd, zelf geprogrammeerd: KNN (vervanger zoeken), beslissingsboom (positie-advies), neuraal netwerk (koopjesradar) en genetisch algoritme (transferplan), met een trainingsscript en eerlijke test op 20% van de spelers. De agent kiest nu tussen vier tools. Nieuw design voor het dashboard (drie ontwerpen vergeleken, gekozen voor de layout van "clubdossier" met de warme donkere kleuren van "matchday"). Club, positie en competitie typen met suggesties in plaats van keuzelijsten, keuze tussen een licht en donker thema. Alles nagelopen en een fout in de agent opgelost (crash bij een ontbrekend argument). 54 tests | 3 uren 45 minuten |
| 16/12/2026 | Milestone 4 afwerken | Plaats in de baseline klopte niet met de baseline-kolom (budget van de club). Nu berekend in dezelfde lijst met test. Pull request en merge naar `main`, online gecontroleerd, branch `milestone-4` verwijderd | 30 minuten |
| 18/12/2026 | Milestone 4 indienen | demo gegeven aan de docent | 20 minuten |
| 20/12/2026 | Afronding: feedback van de demo | Branch `finaal`. Invoercontrole op alle getallen (geen negatieve leeftijd meer) in het dashboard, de API en de tools van de agent. Het antwoord van de agent komt nu altijd overeen met de getoonde lijst (veld voor de marktwaarde bij de koopjes, elke positie één keer in een plan, de agent stopt zodra een tool iets vindt). Overbodig commentaar verwijderd. Getest in de browser | 1 uur en 15 minuten |
| 23/12/2026 | Afronding: laatste verbeteringen | Transferplan zonder budget gebruikt het clubbudget per speler maal het aantal posities, in plaats van een verzonnen bedrag. Foutmelding bij een getal pas na het verlaten van het veld. README en logboek bijgewerkt. 59 tests | 25 minuten |

## 4. Technische keuzes

| Keuze | Alternatief | Waarom deze keuze |
|---|---|---|
| Microsoft Azure | AWS, Google Cloud | Sluit aan op het gekozen leerpad (AZ-900) en er zijn studentencredits. |
| Python met FastAPI | Node.js (eerste versie) | Python is toegelaten in het AI-vak en heeft de meeste bibliotheken voor de personalisatie in Milestone 4. FastAPI lijkt op Express (een functie per endpoint) en maakt zelf API-documentatie op `/docs`. De parameters controleer ik zelf met `if`-regels. |
| Uvicorn als webserver | Geen | FastAPI beschrijft alleen de endpoints; uvicorn ontvangt de verzoeken en geeft ze door. |
| Data in één JSON-bestand in de repository | Databank | Voor 4.244 spelers is een bestand voldoende en het project blijft werken zonder externe diensten. Een databank kan later nog als aparte container. |
| Rolscore als gewogen gemiddelde per positie | Eén score voor iedereen (bv. doelpunten en assists) | De eerste versie beoordeelde alleen aanvallers eerlijk. Met een rolprofiel per positie telt voor elke rol wat daar belangrijk is. De gewichten staan apart bovenaan `recommender.py`, zodat ze in Milestone 4 per club kunnen verschillen. |
| Filters als queryparameters op één endpoint | Aparte endpoints per filter | De AI-agent kan later hetzelfde endpoint aanroepen met de filters die hij uit een zin haalt. |
| Indeling in `backend/` en `frontend/` | Alles in één map | Elk deel wordt in Milestone 2 een eigen container. |
| Twee containers: `backend` en `frontend` (Milestone 2) | Eén container die alles doet | De opdracht vraagt de app op te splitsen in logische componenten. Zo heeft elk deel zijn eigen Dockerfile, net zoals in het DevOps-vak. Beide staan in één repository en `docker-compose.yml` start ze samen. |
| `docker-compose.yml` | Elke container apart starten met `docker build` en `docker run` | Eén kort commando (`docker compose up --build`) start beide containers in de juiste volgorde, en compose leest de instellingen uit `.env`. |
| `python:3.13-slim` als basis voor beide containers | Volledige Python-image | Kleiner: sneller te bouwen en straks goedkoper om naar Azure te sturen. Een vaste versie (3.13) zorgt dat de build later hetzelfde resultaat geeft. |
| `.dockerignore` in de backend | Alles kopiëren | De bronbestanden (60 MB), de tests en het datascript zijn niet nodig om de API te laten draaien. |
| Het datascript als ETL met pandas (Extract, Transform, Load) | Zelf lussen schrijven over de CSV-bestanden | Zo heb ik het geleerd in Data Engineering en Data Science Fundamentals: `read_csv`, filteren, `groupby` om op te tellen en `merge` om de twee bronnen te koppelen. pandas is alleen nodig voor het script, niet voor de app zelf. |
| Het datascript leest de bronbestanden uit een map (`data/bronnen/`) in plaats van ze zelf te downloaden | Automatisch downloaden in het script | Ik bewaar de bronbestanden zelf, zodat het project blijft werken als de downloadlinks verdwijnen. Zonder downloadcode is het script ook veel korter en eenvoudiger: alleen inlezen, koppelen en wegschrijven. |
| Code zo schrijven dat ze lijkt op wat ik in JavaScript en C# gezien heb | Typische Python-schrijfwijzen | Python ken ik vooral uit notebooks (pandas, scikit-learn); een webapp schreef ik tot nu toe in JavaScript. Zo kan ik elke regel uitleggen. Bv. `recommend` geeft één dictionary terug in plaats van twee waarden tegelijk, en het dashboard leest de filters met `document.querySelector`. |
| De poort van het dashboard in `.env`, met een standaardwaarde in `docker-compose.yml` | `.env` verplicht maken | `git clone` plus één commando moet volstaan, ook zonder `.env`. Wie een andere poort nodig heeft, past ze aan in `.env`. Er zijn nog geen geheime sleutels: lokaal bouwen en de pipeline hebben er geen nodig. De eerste komen in Milestone 3 (toegang tot Azure, als GitHub-secret) en Milestone 4 (sleutel van de AI-agent, in `.env`). |
| Een echt `.env`-bestand (niet op GitHub), zonder `.env.example` (Milestone 3) | `.env.example` in de repo als voorbeeld | Op vraag van de docent bij de demo van Milestone 2. De instellingen staan nu in een tabel in de README. `.env` blijft in `.gitignore`, en `docker-compose.yml` heeft standaardwaarden, zodat `git clone` plus één commando nog steeds werkt. |
| Azure Container Apps (Milestone 3) | Azure App Service, een virtuele machine | Draait mijn twee Docker-containers zoals ze zijn. Het verbruiksplan heeft een gratis tegoed per maand (180.000 vCPU-seconden, 360.000 GiB-seconden, 2 miljoen verzoeken), en de containers schalen naar nul als niemand de app gebruikt. |
| Regio Belgium Central (Milestone 3) | West Europe, France Central | West Europe is niet toegelaten voor Azure for Students. Van de toegelaten regio's ligt Belgium Central het dichtst bij mijn gebruikers en ikzelf (Belgische clubs), dus de app is er het snelst. |
| GitHub Container Registry (`ghcr.io`) voor de images (Milestone 3) | Docker Hub, Azure Container Registry | Staat naast mijn code en pipeline op GitHub. De pipeline logt in met `GITHUB_TOKEN`, dat GitHub zelf aanmaakt: geen extra secret. Gratis voor publieke images, terwijl Azure Container Registry maandelijks geld kost. Docker Hub zou een extra account en secret vragen. |
| Logboeken van Container Apps niet opslaan (Milestone 3) | Logboeken bewaren in Log Analytics | Bewaren kost geld per GB. Live meekijken in de logboeken kan nog altijd. |
| De pipeline logt bij Azure in zonder wachtwoord: beheerde identiteit `id-github-deploy` met een federatieve referentie (Milestone 3) | Een service principal met een wachtwoord (client secret) in GitHub-secrets | Er is geen wachtwoord dat kan uitlekken of verlopen. Azure vertrouwt alleen pushes naar `main` van mijn repository. In GitHub-secrets staan alleen drie ID's. |
| De identiteit krijgt de rol Inzender, alleen op de resourcegroep (Milestone 3) | Inzender of Eigenaar op het hele abonnement | De pipeline mag alleen mijn Container Apps bijwerken, niets daarbuiten. |
| Deploy alleen bij een push naar `main`, en alleen als de tests slagen (Milestone 3) | Bij elke push deployen | Op `main` staat alleen afgewerkte code. Falen de tests, dan blijft de vorige versie online. |
| Elk image krijgt de commit als tag (`github.sha`) (Milestone 3) | Alleen `latest` | Bij elke deploy is er een nieuwe versie, en je weet altijd welke code online staat. |
| Het dashboard kiest het adres van de API zelf: `localhost` op mijn pc, de Azure-URL online (Milestone 3) | Twee versies van het dashboard | Eén `if` in de JavaScript; hetzelfde dashboard werkt lokaal en online. |
| GitHub Actions bij elke push op elke branch | Alleen op `main` | De opdracht vraagt een build bij elke push. Zo wordt ook het werk op `milestone-2` gecontroleerd voor het naar `main` gaat. |
| Personalisatie per club met drie onderdelen: tactiek 70%, speelstijl 20%, omgeving 10% (Milestone 4) | Eén vast profiel per club dat ik zelf invul | Werkt voor elke club in de data, niet alleen voor Union. Zo is het aantoonbaar: twee clubs krijgen met dezelfde filters een andere lijst. Tactiek bepaalt wie goed genoeg is; omdat de tactiekscores dicht bij elkaar liggen, geven stijl en omgeving de doorslag tussen spelers van een vergelijkbaar niveau (zie de problemen bij Milestone 4). Met 50/30/20 woog de omgeving te zwaar: bijna elke aanbeveling speelde al in België, ook als ze een stuk zwakker was. |
| Speelstijl met cosine similarity op het verschil met een gemiddelde speler op dezelfde positie (Milestone 4) | Cosine op de gewone eigenschappen, of euclidische afstand (KNN) | Cosine en KNN komen uit het AI-vak (les 5 en 8). Op de gewone eigenschappen (allemaal tussen 0 en 100) ligt de cosine voor bijna iedereen rond 0,98, en dan zegt ze niets. Door eerst het gemiddelde van de positie af te trekken, vergelijk ik waarin een speler sterk is (de stijl) en niet hoe goed hij is. Een euclidische afstand zou betere spelers dan de huidige spelers van de club afstraffen. |
| De formatie van een club uit de data halen: de formatie die ze dit seizoen het vaakst speelde (Milestone 4) | De formatie zelf invullen per club | Werkt automatisch voor alle 208 clubs. De gebruiker of de agent kan een andere formatie opgeven ("wij spelen 3-5-2"). |
| Omgeving = al in de competitie gespeeld (100) of zelfde land (50) (Milestone 4) | De stad of regio vergelijken | In de data staat per wedstrijd de competitie, niet de stad. "Kent de competitie" is een goede inschatting van het aanpassingsrisico. |
| Google Gemini als taalmodel van de agent, gratis plan (Milestone 4) | Azure AI Foundry, GitHub Models, betalende aanbieders | Azure for Students krijgt 0 tokens per minuut voor elk model in Azure AI Foundry, en GitHub Models is op 30/07/2026 stopgezet. Gemini heeft een gratis plan zonder betaalgegevens, dus er kan niets aangerekend worden. |
| Het `openai`-pakket om met Gemini te praten (Milestone 4) | Het eigen pakket van Google | Gemini begrijpt hetzelfde formaat als OpenAI. Wisselen van taalmodel vraagt dan alleen andere waarden in `.env`, geen andere code. |
| Een eigen agent-lus in Python (Milestone 4) | Een kant-en-klare agent van een cloudplatform | Zo staat elke stap uit les 12 in mijn eigen code (function calling, Sense-Plan-Act-Learn met een maximum aantal pogingen) en kan ik ze uitleggen. Het dashboard toont de stappen. |
| De sleutel van het taalmodel in `.env` (lokaal) en als secret in de Container App (online) (Milestone 4) | De sleutel in de code of in de frontend | Een sleutel hoort nooit in de code. Alleen de backend kent de sleutel; de browser praat nooit rechtstreeks met Gemini. |
| Speelstijl: het profiel eerst centreren op het eigen gemiddelde van de speler (Milestone 4) | Alleen het verschil met het gemiddelde van de positie | Zonder centreren is een topspeler op alles "sterker" en lijkt hij op elke andere topspeler: bij Juventus scoorde de top 50 allemaal 79 tot 99. Na het centreren vergelijkt de cosine alleen de vorm van het profiel (waarin is hij relatief sterk), en loopt de score van 38 tot 93. |
| Budget per club = gemiddelde van de vijf duurste eigen spelers (Milestone 4) | Geen budget, of het budget zelf invullen per club | Werkt automatisch voor alle 208 clubs. Union krijgt ± €16 mln, Juventus ± €43 mln: zo krijgt geen enkele club nog spelers van €80 mln voorgesteld die ze nooit zou kopen. |
| Omgeving: 100 / 60 / 30 in plaats van 100 / 50 / 0 (Milestone 4) | Omgeving zwaarder laten wegen | Met 0 voor een nieuwe omgeving kende bijna de hele top de competitie al. Een nieuwe omgeving is een risico, geen uitsluiting. |
| Vier AI-modellen zelf programmeren in Python, met de stappen uit de lessen (Milestone 4) | scikit-learn gebruiken | Zo herken ik elke stap uit het AI-vak (Distance, Gini, BestSplit, TrainStap, Selection, Crossover, Mutation) en kan ik elke regel uitleggen. De datasets zijn klein genoeg (4.244 spelers). |
| Elk model een duidelijke plaats in het verhaal van een scout (Milestone 4) | Modellen naast elkaar zonder verband | Shortlist → vervanger zoeken (KNN) → koopjes (neuraal netwerk) → transferplan (genetisch algoritme), met positie-advies (beslissingsboom) als label overal. De agent kiest de tool. Zo vormt het één geheel. |
| De boom en het netwerk één keer trainen met een script en bewaren in `data/models.json` (Milestone 4) | Trainen bij het opstarten van de app | Op Azure schaalt de app naar nul; bij elke cold start opnieuw trainen zou het opstarten trager maken. Het script meet eerst eerlijk op 20% testspelers die het model niet zag. |
| Het neurale netwerk leert de log10 van de marktwaarde (Milestone 4) | De marktwaarde zelf | Een sigmoid geeft een getal tussen 0 en 1, en marktwaarden lopen van €25 k tot €180 mln. Met log10 telt het verschil tussen 1 en 2 miljoen even zwaar als tussen 10 en 20 miljoen. |
| Design: layout van "clubdossier" met de kleuren van "matchday" (Milestone 4) | Het eerste dashboard (twee kolommen met grote kaarten) | Drie ontwerpen naast elkaar bekeken. Het clubdossier is het duidelijkst (de club eerst, dan de tools in tabs), het warme donkere kleurgebruik geeft meer sfeer. |
| Club, positie en competitie typen met suggesties via een HTML `<datalist>` (Milestone 4) | Keuzelijsten (`<select>`), of een JavaScript-bibliotheek voor autocomplete | Met 208 clubs en 13 competities is scrollen in een lijst traag; typen ("brug") is sneller. Een `<datalist>` zit standaard in HTML, dus geen extra bibliotheek. De lijst laadt pas opnieuw bij een geldige keuze. |
| Licht en donker thema met CSS-variabelen (Milestone 4) | Twee aparte stylesheets | Alle kleuren stonden al in variabelen (`--bg`, `--text`, …). Het lichte thema geeft dezelfde variabelen andere waarden. De knop zet `data-theme="light"` op de pagina en de browser onthoudt de keuze. Donker blijft de standaard. |

### De keuze van de data

De data was de moeilijkste keuze. Er zijn drie opties geprobeerd:

1. **StatsBomb Open Data.** Heel gedetailleerde wedstrijddata, maar volledige
   competities zijn er alleen voor seizoen 2015/2016, er zit geen leeftijd of
   marktwaarde in en de ruwe data mag niet in een publieke repository.
2. **Alleen Transfermarkt.** Actueel (seizoen 2025/2026) en met marktwaarde,
   maar per speler zijn er enkel minuten, doelpunten, assists en kaarten.
   Verdedigers en doelmannen konden daardoor alleen op ploegcijfers
   beoordeeld worden, zodat een goede verdediger bij een zwakke ploeg te laag
   scoorde.
3. **EA Sports FC 26 samen met Transfermarkt (gekozen).** EA levert per
   speler individuele eigenschappen van 0 tot 100 voor elke positie.
   Transfermarkt levert marktwaarde, leeftijd, club en de echte
   seizoenscijfers.

Gratis en actuele wedstrijdstatistieken met verdedigende cijfers bleken niet
beschikbaar: FBref heeft zijn geavanceerde statistieken in januari 2026
verwijderd en Sofascore laat geen automatische toegang toe.

Bekende beperkingen van de gekozen data:

- De eigenschappen zijn inschattingen van EA Sports, geen gemeten
  wedstrijdstatistieken.
- De twee bronnen worden gekoppeld op naam en leeftijd. Dat lukt voor 4.244
  van de 5.855 spelers; wie anders gespeld is, ontbreekt.
- 13 competities. De Russische competitie zit niet in EA FC; Griekenland en
  Oekraïne zijn maar gedeeltelijk gedekt.
- De Transfermarkt-dataset wordt sinds juli 2026 niet meer bijgewerkt. De
  bronbestanden zijn daarom lokaal bewaard.

## 5. Waar liep het vast, wat ging vlot

### Milestone 1

**Wat vond ik moeilijk?**
De opstart: van het idee naar een echte baseline gaan. Ik wilde in Milestone 1
al tonen wat de bedoeling van het eindproduct is, terwijl er nog geen AI-agent
en geen personalisatie per club is.

**Wat ging vlot?**

- De codestructuur opzetten, zoals we dat eerder in de opleiding geleerd
  hebben.
- Een eenvoudige frontend maken met filters. Die toont al duidelijk wat later
  met de AI-agent en de personalisatie mogelijk wordt.
- De documentatie: beschrijven wat er gebeurt en hoe.

**Technische problemen en hoe ze opgelost zijn:**

| Probleem | Oplossing |
|---|---|
| De eerste baseline (doelpunten en assists) zette doelmannen en verdedigers altijd onderaan. | Rolprofiel per positie. |
| Geen enkele gratis bron had tegelijk actuele data, marktwaarde en individuele cijfers voor elke positie. | Twee bronnen combineren (zie punt 4). |
| Het downloaden van de bronbestanden vanuit Python bleef minutenlang hangen. | Het netwerk ondersteunt geen IPv6 en Python probeerde die adressen eerst. Opgelost met een aanpassing in het script; in Milestone 2 is het downloaden helemaal uit het script gehaald (zie punt 4). |
| Namen zijn in de twee bronnen soms anders gespeld. | Namen worden vergeleken zonder accenten en hoofdletters, samen met de leeftijd. Een ruimere regel gaf foute koppelingen en is niet gebruikt. |
| Bij doelmannen staan de keeperseigenschappen in het EA-bestand in andere kolommen. | Aparte kolomtoewijzing voor doelmannen in het script. |

### Milestone 2

**Wat vond ik moeilijk?**
Opnieuw uitzoeken hoe Dockerfiles werken, en vooral hoe je met secrets omgaat:
die mogen nooit op GitHub terechtkomen. Op dit moment zijn er nog geen
secrets, wat het eenvoudiger maakte. De aanpak staat wel al klaar met `.env`
en `.env.example`.

**Wat ging vlot?**

- Eens ik vertrokken was liep het vlot, ook de pipeline met GitHub Actions.
- Ik heb mijn project van het vak DevOps opnieuw bekeken om te zien hoe alles
  werkte en hoe ik het hier het best kon toepassen.
- De Dockerfiles zijn niet te complex gemaakt, maar wel volledig in orde.

**Technische problemen en hoe ze opgelost zijn:**

| Probleem | Oplossing |
|---|---|
| In Milestone 1 serveerde de backend ook het dashboard. In een aparte container kan dat niet meer. | De backend serveert alleen nog de API; het dashboard heeft een eigen container. |
| Het dashboard en de API draaien op een ander adres (poort 8080 en 8000). Een browser blokkeert dan standaard de verzoeken van het dashboard naar de API. | CORS ingesteld in de backend, zodat de API verzoeken van het dashboard toelaat. Er is een test die dat controleert. |

### Milestone 3

**Wat vond ik moeilijk?**
Van nul uitzoeken hoe Azure werkt en in elkaar steekt. We hadden nog nooit
Azure of een ander cloudplatform gebruikt, dus voor de eerste keer was het goed
zoeken en stap voor stap werken. Daarbij heb ik wel wat hulp van Claude AI
gebruikt om enkele stappen verduidelijkt te krijgen.

Ook de verbinding tussen GitHub en Azure was even zoeken: de pipeline krijgt
haar gegevens via de secrets van de repository, niet via `.env`, want `.env`
staat alleen op mijn pc. Daarnaast is er nog `GITHUB_TOKEN`, dat GitHub zelf
aanmaakt om de images op te slaan.

In het begin wist ik ook niet goed hoe de frontend online de gegevens van de
backend kreeg. Dat werd duidelijk met de twee Container Apps in dezelfde
omgeving: de browser laadt het dashboard van de frontend en vraagt de spelers
rechtstreeks op bij de backend.

**Wat ging vlot?**

- Eens ik wist waar alles stond, ging de rest vlot: het kostenbeheer instellen
  en de pipeline uitbreiden tot CI/CD, zodat alles in 1 pipeline verloopt.
- Ik heb voor GitHub Container Registry gekozen om de Docker-images te
  bewaren. Zo haalt Azure de images rechtstreeks van GitHub, naast mijn code.

**Technische problemen en hoe ze opgelost zijn:**

| Probleem | Oplossing |
|---|---|
| Het aanmaken van de Container Apps in West Europe werd geweigerd (`RequestDisallowedByAzure`). | Azure for Students laat maar enkele regio's toe. In het beleid (Policy) van het abonnement de toegelaten regio's opgezocht en Belgium Central gekozen. |
| Na het wijzigen van de regio stond het tabblad Container terug op Azure Container Registry. | Opnieuw ingevuld: Docker Hub of andere registers, openbaar, `ghcr.io`. |
| Azure kon de images niet ophalen, want ze waren privé in GitHub Container Registry. | De twee packages op GitHub op Public gezet; ze bevatten geen secrets. |
| Het dashboard gebruikte altijd `localhost:8000` als adres van de API, ook online. | Het dashboard kiest het adres op basis van waar het geopend wordt. |
| Online toonde het dashboard soms het resultaat van een vorige filter. Bij elke toets in een invulveld vertrekt een aanvraag, en online kan een oud antwoord na een nieuw aankomen. Lokaal gaat dat zo snel dat het niet opviel. | Elke aanvraag krijgt een volgnummer; het dashboard toont alleen het antwoord op de laatste aanvraag. |
| Online duurt de eerste aanvraag na een tijd zonder bezoekers tot 40 seconden. De containers schalen naar nul en moeten dan eerst opstarten. | Bewust zo gelaten: naar nul schalen houdt de kosten op nul. Het dashboard toont nu "Aanbevelingen laden…" zolang het wacht. Voor een demo de app vooraf openen. |

### Milestone 4

**Wat vond ik moeilijk?**
De start: mijn volledige idee verder uitwerken met de personalisatie die we in
het AI-vak geleerd hebben. In het AI-vak pasten we elk model toe op een
aparte kleine oefening. Hier moest ik zelf bedenken waar elk model past in
het werk van een scout en de methodes omzetten naar mijn eigen data.

Ook de eerste versie beoordelen was niet eenvoudig. Op het eerste zicht
werkte alles maar pas toen ik een grote club zoals Juventus probeerde zag
ik dat de personalisatie vooral de beste spelers teruggaf in plaats van
spelers die echt bij de club passen.

Daarnaast vroeg het een paar pogingen om een gratis taalmodel voor de agent te
vinden: Azure AI Foundry gaf geen quotum voor studenten en GitHub Models was
stopgezet.

**Wat ging vlot?**

- Eens ik aan de slag was, ging het vlot om zaken aan te passen en toe te
  voegen omdat ik stap voor stap zag wat ik nog moest doen en ook wilde doen.
- De modellen uit het AI-vak (KNN, beslissingsboom, neuraal netwerk en
  genetisch algoritme) kon ik met dezelfde stappen als in de lessen in Python
  programmeren.
- De basis van de vorige milestones bleef staan: Docker, de pipeline en Azure
  moesten niet aangepast worden. Alleen de sleutel van het taalmodel kwam erbij
  als secret.
- Het nieuwe design aangezien het vorige heel basic was en heb het nu veel aangenamer gemaakt om te bezoeken en naar te   kijken.

**Technische problemen en hoe ze opgelost zijn:**

| Probleem | Oplossing |
|---|---|
| In Azure AI Foundry kon ik een resource maken, maar geen model: elk model staat op 0 tokens per minuut voor Azure for Students. | Overgestapt naar Google Gemini (gratis plan). De Foundry-resource verwijderd, zodat de resourcegroep alleen bevat wat gebruikt wordt. |
| GitHub Models, het eerste alternatief, antwoordde alleen "OK", ook zonder sleutel. | Het was stopgezet op 30/07/2026. Gemini gekozen; het token van GitHub verwijderd. |
| Python bleef hangen bij het verbinden met Gemini. | Zelfde oorzaak als in Milestone 1: IPv6 werkt niet op mijn netwerk. De verbinding gebruikt nu altijd IPv4. |
| Gemini gaf een fout (400) bij de tweede stap van de agent: "missing thought_signature". | Gemini voegt aan elke tool-aanroep een handtekening toe en wil die ongewijzigd terug. Het antwoord van het model wordt nu ongewijzigd terug in het gesprek gezet. |
| De agent zette voor "kent de omgeving" het filter competitie op Jupiler Pro League, verzon soms een leeftijd, en "jonger dan 23" werd 23. | De instructies voor het model aangescherpt (de omgeving zit al in de score, geen filters invullen waar niet om gevraagd wordt, "jonger dan X" = X - 1). Het dashboard toont de gekozen filters, en een vervolgvraag kan ze bijsturen. |
| Na 4 zoekpogingen (bij een onmogelijke vraag) had de agent spelers gevonden, maar geen eindantwoord meer gegeven. | Vond hij spelers, dan vraagt hij het model nog één keer om een antwoord, zonder dat het nog mag zoeken. |
| Union heeft geen vleugelverdedigers in de data: haar wingbacks staan in EA FC als vleugelspeler. De speelstijl was dan altijd neutraal. | Heeft een club niemand op een positie, dan vergelijken we met de positie die er het dichtst bij ligt (vleugelverdediger ↔ vleugelspeler). |
| Juventus kreeg Hakimi (€80 mln) en andere wereldtoppers voorgesteld: de personalisatie gaf vooral de beste spelers die ooit in de Serie A speelden. | Drie oorzaken gevonden: geen budget, de omgeving was voor de hele top 100, en de speelstijl mat eigenlijk het niveau. Opgelost met een budget per club, een zachtere omgevingsscore en een gecentreerd stijlprofiel. Nu krijgt Juventus als vleugelverdediger o.a. Miguel Gutiérrez (Napoli, €22 mln). |
| De nauwkeurigheid van de beslissingsboom was eerst 70,6%, maar gemeten na het hertrainen op alle spelers (ook de testspelers). | Eerst meten op de testset, dan pas hertrainen. Het eerlijke cijfer is 68,5%. |
| De agent gaf een serverfout (500) als het taalmodel een verplicht gegeven vergat, bv. de club. | Elke tool controleert eerst of alle verplichte gegevens er zijn. Ontbreekt er iets, dan krijgt het model een foutmelding terug en probeert het opnieuw, net zoals bij een ongeldige waarde. Er zijn tests voor bijgekomen. |
| Bij "Vergelijk met baseline" klopte de plaats niet: bij Como stond "baseline #4 → #1" bij Scalvini, terwijl hij in de baseline-kolom op plaats 8 stond. De plaats werd berekend in de lijst mét het budget van de club, de baseline-kolom heeft geen budget. | De plaats wordt nu berekend in precies dezelfde lijst als de baseline-kolom. Wie er alleen via het positie-advies bij komt, krijgt "niet in baseline". Er is een test voor bijgekomen. |
| De gewichten 70/20/10 zeggen niet hoe zwaar elk onderdeel echt doorweegt. Gemeten bij vier clubs: de tactiekscores van de kandidaten liggen dicht bij elkaar (meestal 70 tot 85), stijl en omgeving lopen veel verder uiteen. De echte invloed op de rangschikking is ongeveer tactiek 35-40%, stijl 35-40%, omgeving 25%. | Getest om de scores eerst te herschalen (min-max), zodat tactiek echt 70% weegt. Dan kwamen opnieuw oudere wereldtoppers bovenaan (Lewandowski voor Union, Van Dijk voor Club Brugge). De berekening bewust zo gelaten: tactiek bepaalt wie goed genoeg is, stijl en omgeving kiezen wie het best past. De uitleg in de app, de README en de code is aangepast, zodat ze eerlijk zegt hoe het werkt. |

### Afronding

Na de demo van Milestone 4 heb ik de laatste punten afgewerkt op de branch `finaal`.

| Probleem | Oplossing |
|---|---|
| Je kon een negatieve leeftijd invullen (opmerking van de docent). | Het minteken wordt tegengehouden. Elk getal wordt gecontroleerd met de grenzen van het veld: bij een foute waarde krijgt het veld een rode rand en een duidelijke melding. De API en de tools van de agent controleren dezelfde grenzen voor de leeftijd (15 tot 50). |
| Het antwoord van de agent kwam soms niet overeen met de eerste speler in de lijst. Bij "koopjes onder 2 miljoen" had de koopjestab geen veld voor de prijs, en een transferplan met twee keer dezelfde positie kon het dashboard niet tonen. | Veld voor de marktwaarde toegevoegd aan de koopjestab, en elke positie mag maar één keer in een plan. De agent stopt met zoeken zodra een tool iets vindt, zodat hij altijd over de getoonde lijst praat. De nummer 1 staat altijd in het antwoord. Wijzig je zelf een filter, dan verdwijnt het oude antwoord. |
| De code bevatte veel commentaar dat alleen herhaalde wat er al stond. | Overbodig commentaar verwijderd; alleen het waarom en de stappen van de algoritmes blijven staan. |
| Vroeg je de agent een transferplan zonder bedrag dan verzon hij zelf een budget (bij Union € 50 mln). | Het budget is nu optioneel: zonder bedrag geldt het budget van de club per speler, maal het aantal posities. Zo werkt het hetzelfde als de shortlist. |
| Terwijl je een getal typte, verscheen even een foutmelding (bij de 2 van 22). | De melding verschijnt pas als je het veld verlaat met een foute waarde. Tijdens het typen wordt er gewoon niets geladen. |

## 6. Leerpad en certificaat

Microsoft Certified: Azure Fundamentals (AZ-900).

Volgens de docent hoeft het betalende examen niet afgelegd te worden, wel moet ik kunnen aantonen dat ik het leerpad met de meerdere modules gevolgd heb.

- **Stand van zaken:** het volledige leerpad is afgerond op 26/11/2026: de
  drie leertrajecten en hun twaalf modules, elk met de toets aan het einde
  geslaagd. Studietijd volgens Microsoft Learn: 305 minuten.
- **Bewijs:** mijn transcript op Microsoft Learn:
  <https://learn.microsoft.com/nl-nl/users/chaybonverlooy-5666/transcript/7oj2ja6k1xkykpz>

| Leertraject | Modules |
|---|---|
| Cloudconcepten beschrijven | Cloud-computing beschrijven; de voordelen van cloudservices beschrijven; typen cloudservices beschrijven |
| Azure-architectuur en -services beschrijven | De belangrijkste architecturale onderdelen van Azure; Azure-reken- en netwerkservices; Azure-netwerkservices; Azure Storage-services; Azure-identiteit, -toegang en -beveiliging |
| Azure-beheer en -governance beschrijven | Kostenbeheer in Azure; functies en hulpprogramma's voor governance en naleving; functies en hulpprogramma's voor het beheren en implementeren van Azure-resources; bewakingshulpprogramma's in Azure |

In dit project heb ik vooral gebruikt: resourcegroepen, regio's, Container Apps
(rekenkracht), beheerde identiteiten en rollen (identiteit en toegang), en
kostenbeheer met een budget.

## 7. Reflectie op het leerproces

Per milestone: wat heb ik geleerd, wat zou ik anders doen en wat neem ik mee
naar de volgende milestone?

### Milestone 1

**Wat heb ik geleerd?**
Hoe je met een baseline duidelijk kan tonen wat je idee is en waar je met het
project naartoe wil. Daarnaast heb ik leren werken met Visual Studio Code.

**Wat zou ik anders doen?**
Dat kan ik in deze fase nog niet echt zeggen: ik heb het gevoel dat ik alles
doe zoals ik het wil. Het was wel even zoeken naar hoe ik mijn idee kon tonen.
Ik wilde geen simpele recommender op basis van bijvoorbeeld doelpunten en
assists, maar voor elke positie kijken naar de eigenschappen die daar
belangrijk zijn en daarop filteren. Later komen daar complexere filters bij
via de personalisatie en de AI-agent.

**Wat neem ik mee naar de volgende milestone?**
Verder bouwen op wat er staat, en vanuit de indeling in backend en frontend
een goede structuur opzetten voor de pipeline en Docker.

### Milestone 2

**Wat heb ik geleerd?**
Docker en docker-compose toepassen zodat het volledige project met 1 commando start.

**Wat zou ik anders doen?**
Net zoals bij de vorige milestone zou ik niet meteen iets anders doen: deze
milestone was vooral nog steeds het opzetten van het project. In de volgende milestones
wil ik verder gaan met de personalisatie om tot een mooier geheel te komen.

**Wat neem ik mee naar de volgende milestone?**
De duidelijke structuur behouden en op die manier verder bouwen, zodat de app
naar de cloud kan.

### Milestone 3

**Wat heb ik geleerd?**

- Veilig inloggen met een beheerde identiteit, zonder wachtwoord.
- Gegevens voor de pipeline bewaren in de secrets van GitHub in plaats van in
  `.env`. `.env` gebruik ik later wel, in Milestone 4, voor de sleutel van de
  AI-agent op mijn pc.
- Alles rond Azure en cloudplatformen, en de kostenbeheersing die daarbij
  hoort: het gratis tegoed, de budgetalert en containers die naar nul schalen.

**Wat zou ik anders doen?**
Eerder starten met het leerpad voor het certificaat (AZ-900), of toch met
enkele delen ervan, zodat ik de begrippen al begrijp voor ik ermee werk. Voor
de rest ben ik tevreden over hoe ik deze milestone heb aangepakt.

**Wat neem ik mee naar de volgende milestone?**
Verder bouwen op deze pipeline: elke verbetering aan de personalisatie en de
AI-agent komt via een push naar `main` automatisch online.

### Milestone 4

**Wat heb ik geleerd?**

- Een volledig project uitwerken: van helemaal niets naar een volwaardige
  recommendation engine met eigen ideeën en eigen werk, lokaal en online.
- De modellen uit het AI-vak toepassen op echte data en eerlijk meten hoe goed
  ze zijn: met een testset van spelers die het model nooit gezien heeft.
- Hoe een AI-agent met function calling werkt: het taalmodel kiest alleen de
  tool en de filters, mijn eigen code doet het echte werk.
- Kritisch kijken naar het resultaat: een aanbeveling die er goed uitziet is
  nog niet altijd een goede aanbeveling voor die club.

Ik ben zeer tevreden met het eindresultaat en blij met het leertraject.

**Wat zou ik anders doen?**
Dat vind ik nu nog moeilijk te zeggen omdat alles gemaakt is zoals ik het
wilde. Later zal ik waarschijnlijk nog zaken willen toevoegen of aanpassen maar dat is altijd zo. Als ik op het hele traject terugkijk zou ik van bij het begin een volledig en duidelijk plan uitwerken in plaats van telkens in
stukken. Tegelijk hebben de milestones wel geholpen: zo bleef ik telkens nadenken over het project en eraan werken.

**Wat neem ik mee naar de eindpresentatie?**

- Dat ik met trots over mijn project kan praten en het als 1 verhaal kan
  tonen: van de data, via Docker en de pipeline, tot de app op Azure met
  personalisatie en een AI-agent.
- De demo volgt de weg van een scout: een club kiezen, de shortlist met de
  baseline vergelijken, een vervanger zoeken, koopjes vinden en een
  transferplan maken, en tot slot dezelfde vraag in gewone taal aan de agent
  stellen.
- Een sterk voorbeeld om het verschil te tonen: Juventus kreeg eerst Hakimi en
  andere wereldtoppers, nu spelers die binnen het budget en de stijl van de
  club passen.
- Elke stap kunnen uitleggen, ook de cijfers: waarom 70/20/10, hoe goed de
  beslissingsboom en het neurale netwerk zijn en waarom alles gratis blijft.
- De app vooraf openen, zodat de containers al opgestart zijn als de
  presentatie begint.
