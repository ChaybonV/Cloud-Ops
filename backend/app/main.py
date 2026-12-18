import openai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app import knn, transfer_plan
from app.agent import is_configured, run_agent
from app.personalisation import find_bargains, is_valid_formation, recommend_for_club
from app.players import add_model_predictions, load_clubs, load_models, load_players
from app.recommender import ATTRIBUTE_LABELS, DEFAULT_LIMIT, MAX_LIMIT, POSITION_LABELS, recommend

# Lokaal zonder Docker: de instellingen uit .env (in de hoofdmap) inlezen.
# Bestaat het bestand niet (zoals in de container en op Azure), dan gebeurt er niets.
load_dotenv("../.env")

app = FastAPI(
    title="Football Scout Recommender",
    description="Baseline, personalisatie per club, AI-modellen uit het AI-vak en een AI-agent.",
)

# Het dashboard draait in een eigen container, op een ander adres (poort 8080).
# Een browser blokkeert standaard verzoeken naar een ander adres. Met CORS
# zegt de API dat het mag. "*" betekent: vanaf elk adres. Dat is hier geen
# probleem, want de API geeft alleen openbare gegevens. GET is lezen; POST is
# nodig om een vraag naar de agent te sturen, en die stuurt JSON (Content-Type).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

# De data en de getrainde modellen worden één keer ingeladen bij het opstarten.
players = load_players()
clubs = load_clubs()
models = load_models()
add_model_predictions(players, models)

# Lijst van alle competities die in de data voorkomen, alfabetisch.
leagues = []
for player in players:
    if player["league"] not in leagues:
        leagues.append(player["league"])
leagues.sort()


# =============================================================================
# Controles (422 = ongeldige invoer)
# =============================================================================


def check_filters(position=None, league=None, max_age=None, max_market_value=None, min_minutes=0, club=None):
    if position is not None and position not in POSITION_LABELS:
        raise HTTPException(422, "Onbekende positie. Kies uit: " + ", ".join(POSITION_LABELS) + ".")
    if league is not None and league not in leagues:
        raise HTTPException(422, "Onbekende competitie. Kies uit: " + ", ".join(leagues) + ".")
    if max_age is not None and max_age < 15:
        raise HTTPException(422, "max_age moet minstens 15 zijn.")
    if max_market_value is not None and max_market_value < 0:
        raise HTTPException(422, "max_market_value mag niet negatief zijn.")
    if min_minutes < 0:
        raise HTTPException(422, "min_minutes mag niet negatief zijn.")
    if club is not None and club not in clubs:
        raise HTTPException(422, "Onbekende club. De lijst staat in /api/options.")


def check_limit(limit):
    if limit < 1 or limit > MAX_LIMIT:
        raise HTTPException(422, "limit moet tussen 1 en " + str(MAX_LIMIT) + " liggen.")


# =============================================================================
# Shortlist: baseline of gepersonaliseerd
# =============================================================================


# "str | None = None" betekent: de parameter is tekst, maar mag ook ontbreken.
@app.get("/api/recommendations")
def recommendations(
    position: str | None = None,
    league: str | None = None,
    max_age: int | None = None,
    max_market_value: int | None = None,
    min_minutes: int = 0,
    limit: int = DEFAULT_LIMIT,
    club: str | None = None,
    focus: str | None = None,
    formation: str | None = None,
    use_budget: bool = True,
):
    """Geeft de shortlist terug.

    Zonder club: de baseline, gerangschikt op rolscore (voor iedereen gelijk).
    Met club: gepersonaliseerd voor die club (zie personalisation.py).
    focus is een lijst eigenschappen met komma's, bv. "vision,dribbling".
    formation vervangt de formatie uit de data, bv. "3-5-2".
    use_budget: zonder max_market_value het budget van de club gebruiken.
    """
    check_filters(position, league, max_age, max_market_value, min_minutes, club)
    check_limit(limit)

    # "vision,dribbling" -> ["vision", "dribbling"]
    focus_list = None
    if focus is not None:
        if club is None:
            raise HTTPException(422, "focus werkt alleen samen met een club.")
        focus_list = focus.split(",")
        for attribute in focus_list:
            if attribute not in ATTRIBUTE_LABELS:
                raise HTTPException(422, "Onbekende eigenschap in focus: " + attribute + ".")

    if formation is not None:
        if club is None:
            raise HTTPException(422, "formation werkt alleen samen met een club.")
        if not is_valid_formation(formation):
            raise HTTPException(422, "Ongeldige formatie. Gebruik bv. 3-5-2 (samen 10 spelers).")

    # Geen club gekozen: de baseline van milestone 1.
    if club is None:
        result = recommend(players, position, league, max_age, max_market_value, min_minutes, limit)
        return {
            "strategy": "role_score_baseline",
            "personalized": False,
            "total_matching": result["total_matching"],
            "count": len(result["recommendations"]),
            "recommendations": result["recommendations"],
        }

    # Wel een club: gepersonaliseerd.
    result = recommend_for_club(
        players, clubs, club, position, league, max_age, max_market_value, min_minutes, limit,
        focus_list, formation, use_budget,
    )
    return {
        "strategy": "club_personalised",
        "personalized": True,
        "club": result["club"],
        "squad": result["squad"],
        "focus": focus_list,
        "total_matching": result["total_matching"],
        "count": len(result["recommendations"]),
        "recommendations": result["recommendations"],
    }


# =============================================================================
# De tools uit het AI-vak
# =============================================================================


@app.get("/api/players/search")
def search_players(q: str):
    """Zoekt spelers op naam (minstens 2 letters), voor het zoekvak bij 'Vervanger zoeken'."""
    if len(q.strip()) < 2:
        raise HTTPException(422, "Typ minstens 2 letters.")
    return {"players": knn.search_players(players, q.strip())}


@app.get("/api/replacements")
def replacements(
    player_id: str,
    k: int = 5,
    max_age: int | None = None,
    max_market_value: int | None = None,
    min_minutes: int = 0,
):
    """KNN (les 5): de k spelers op dezelfde positie die het meest op deze speler lijken."""
    check_filters(None, None, max_age, max_market_value, min_minutes)
    check_limit(k)
    result = knn.find_replacements(players, player_id, k, max_age, max_market_value, min_minutes)
    if result is None:
        raise HTTPException(404, "Speler niet gevonden.")
    return result


@app.get("/api/bargains")
def bargains(
    club: str,
    position: str | None = None,
    max_age: int | None = None,
    max_market_value: int | None = None,
    min_minutes: int = 900,
    limit: int = DEFAULT_LIMIT,
):
    """Koopjesradar (neuraal netwerk, les 10): spelers die het netwerk veel meer waard schat dan hun prijs."""
    check_filters(position, None, max_age, max_market_value, min_minutes, club)
    check_limit(limit)
    return find_bargains(players, clubs, club, position, max_age, max_market_value, min_minutes, limit)


@app.get("/api/transfer-plan")
def transfer_plan_endpoint(
    club: str,
    positions: str,
    budget: int,
    max_age: int | None = None,
    min_minutes: int = 0,
):
    """Transferplan (genetisch algoritme, les 3): de beste combinatie, één speler per positie, binnen het budget.

    positions: posities met komma's, bv. "FB,AM,ST" (hoogstens 4).
    budget: het totale budget in euro.
    """
    position_list = positions.split(",")
    if len(position_list) > 4:
        raise HTTPException(422, "Kies hoogstens 4 posities.")
    for position in position_list:
        check_filters(position, None, max_age, None, min_minutes, club)
    if budget <= 0:
        raise HTTPException(422, "budget moet groter zijn dan 0.")

    plan = transfer_plan.make_plan(players, clubs, club, position_list, budget, max_age, min_minutes)
    # Een tekst in plaats van een plan = een foutmelding.
    if isinstance(plan, str):
        raise HTTPException(422, plan)
    return plan


@app.get("/api/options")
def options():
    """Geeft de keuzes voor de filters: posities, competities, clubs en eigenschappen."""
    club_names = sorted(clubs)
    return {
        "positions": POSITION_LABELS,
        "leagues": leagues,
        "clubs": club_names,
        "attributes": ATTRIBUTE_LABELS,
        "agent_available": is_configured(),
        "model_scores": models["scores"],
    }


# =============================================================================
# De AI-agent
# =============================================================================


# Wat het dashboard naar de agent stuurt. FastAPI controleert zelf of het klopt.
class AgentQuestion(BaseModel):
    message: str
    history: list[dict] = []
    filters: dict = {}


@app.post("/api/agent")
def agent(question: AgentQuestion):
    """Stuurt een vraag in gewone taal naar de AI-agent (zie agent.py)."""
    if not is_configured():
        # 503 = de dienst is (nu) niet beschikbaar.
        raise HTTPException(503, "De AI-agent is niet ingesteld: er is geen AI_API_KEY.")
    if question.message.strip() == "":
        raise HTTPException(422, "Typ eerst een vraag.")

    try:
        return run_agent(question.message, question.history, question.filters, players, clubs, leagues)
    except openai.RateLimitError:
        # 429 = te veel aanvragen: de gratis limiet van het taalmodel is bereikt.
        raise HTTPException(429, "Te veel vragen na elkaar. Wacht even en probeer opnieuw.")
    except openai.APIError as error:
        # 502 = de dienst achter onze API (het taalmodel) gaf een fout.
        raise HTTPException(502, "Het taalmodel gaf een fout: " + str(error))
