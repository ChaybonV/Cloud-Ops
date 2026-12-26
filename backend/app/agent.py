"""De AI-agent: zet een vraag in gewone taal om naar de juiste tool (AI-vak, les 12).

Het taalmodel (Google Gemini) voert zelf niets uit. Het kiest een tool en de
argumenten als JSON (function calling). Mijn code voert de tool uit.

Sense: de vraag en de huidige filters lezen.
Plan:  het taalmodel kiest een tool en de argumenten.
Act:   mijn code voert de tool uit.
Learn: bij een fout of 0 resultaten probeert het model opnieuw, tot MAX_STEPS.
"""

import json
import os

import httpx2
import openai
from openai import OpenAI

from app import knn, transfer_plan
from app.personalisation import find_bargains, is_valid_formation, recommend_for_club
from app.recommender import ATTRIBUTE_LABELS, MAX_AGE, MIN_AGE, POSITION_LABELS

# Hoe vaak het model maximaal mag nadenken en een tool gebruiken voor één vraag.
MAX_STEPS = 4

# Hoeveel spelers het model te zien krijgt na een tool.
RESULTS_FOR_MODEL = 5

# Hoeveel eerdere berichten van het gesprek ik meestuur (het geheugen van de agent).
MAX_HISTORY = 6

# De argumenten die elke tool zeker nodig heeft.
REQUIRED_ARGUMENTS = {
    "zoek_spelers": ["club"],
    "zoek_vervanger": ["player_name"],
    "zoek_koopjes": ["club"],
    "maak_transferplan": ["club", "positions"],
}

SYSTEM_PROMPT = """Je bent een scoutingsassistent voor voetbalclubs. Je hebt vier tools:
- zoek_spelers: een shortlist voor een positie of profiel, gepersonaliseerd voor de club.
- zoek_vervanger: spelers die het meest lijken op één bepaalde speler (KNN).
- zoek_koopjes: spelers die meer waard zijn dan hun prijs, volgens een neuraal netwerk.
- maak_transferplan: de beste combinatie van spelers voor meerdere posities samen, binnen één budget.
Kies de tool die bij de vraag past. Verzin nooit zelf spelers: noem alleen spelers die een tool teruggeeft.

Regels:
- In het bericht staan de huidige filters. Neem die over en pas alleen aan
  wat de gebruiker vraagt. Zo kan de gebruiker zijn vraag stap voor stap verfijnen.
- Vul geen filters in waar de gebruiker niet om vraagt (bv. geen leeftijd als
  hij niets over leeftijd zegt).
- De club staat in de huidige filters. Verander de club alleen als de gebruiker
  een andere club bij naam noemt.
- Leeftijd: "jonger dan X" betekent max_age X min 1; "hoogstens X" betekent max_age X.
- Bedragen zijn in euro: "5 miljoen" = 5000000.
- Zet wensen over de speelstijl om naar focus-eigenschappen, bijvoorbeeld:
  creatief -> vision, short_passing, dribbling; snel -> pace;
  sterk in de lucht -> heading_accuracy, strength; goede afwerker -> finishing.
- Noemt de gebruiker een formatie (bv. "wij spelen 3-5-2"), vul dan formation in.
- Of een speler de omgeving kent, zit al automatisch in de score. Gebruik daarvoor
  niet het filter league. Gebruik league alleen als de gebruiker uitdrukkelijk
  spelers uit één competitie wil.
- Een transferplan heeft hoogstens één speler per positie. Vraagt de gebruiker er twee voor
  dezelfde positie, maak dan een plan met die positie één keer en zeg dat erbij.
- Krijg je 0 resultaten terug, versoepel dan één filter (bv. iets ouder of iets
  duurder) en probeer opnieuw.

Antwoord daarna kort in het Nederlands, in gewone zinnen zonder opmaak (geen ** of
opsommingstekens), hoogstens 4 zinnen: welke tool en filters je gebruikte, en
waarom de beste speler of het plan bij de club past. De beste speler is altijd
die met plaats 1: de gebruiker ziet dezelfde lijst in dezelfde volgorde."""


def get_settings():
    """Leest de instellingen van het taalmodel uit de omgevingsvariabelen."""
    return {
        "endpoint": os.environ.get("AI_ENDPOINT", "https://generativelanguage.googleapis.com/v1beta/openai/"),
        "model": os.environ.get("AI_MODEL", "gemini-3.5-flash-lite"),
        "api_key": os.environ.get("AI_API_KEY", ""),
    }


def make_client(settings):
    """Maakt de verbinding met het taalmodel.

    Ik verbind altijd via IPv4: op sommige netwerken werkt IPv6 niet, en dan
    blijft Python hangen. local_address "0.0.0.0" betekent: gebruik een IPv4-adres.
    timeout: na 60 seconden stopt de aanvraag in plaats van eindeloos te wachten.
    """
    http_client = openai.DefaultHttpxClient(transport=httpx2.HTTPTransport(local_address="0.0.0.0"))
    return OpenAI(
        base_url=settings["endpoint"],
        api_key=settings["api_key"],
        http_client=http_client,
        timeout=60,
        max_retries=1,
    )


def is_configured():
    """True als er een sleutel is ingesteld: zonder sleutel kan de agent niet werken."""
    return get_settings()["api_key"] != ""


# --- De tools: hoe het model ze ziet ---


def make_tools(club_names, leagues):
    """De beschrijving van de vier tools, in het formaat dat het taalmodel verwacht.

    Het model leest deze beschrijvingen en kiest een tool. "enum" betekent:
    alleen een van deze waarden is toegelaten.
    """
    club = {"type": "string", "enum": club_names, "description": "De club waarvoor gezocht wordt."}
    position = {
        "type": "string",
        "enum": list(POSITION_LABELS),
        "description": "Positie: " + json.dumps(POSITION_LABELS, ensure_ascii=False),
    }
    max_age = {"type": "integer", "description": "Maximale leeftijd. Alleen invullen als de gebruiker een leeftijd noemt."}
    max_value = {
        "type": "integer",
        "description": "Maximale marktwaarde in euro. Alleen invullen als de gebruiker een bedrag noemt.",
    }

    search = {
        "name": "zoek_spelers",
        "description": "Zoekt een shortlist van spelers, gepersonaliseerd voor een club.",
        "parameters": {
            "type": "object",
            "properties": {
                "club": club,
                "position": position,
                "league": {"type": "string", "enum": leagues, "description": "Alleen spelers uit deze competitie."},
                "max_age": max_age,
                "max_market_value": max_value,
                "min_minutes": {
                    "type": "integer",
                    "description": "Minimum aantal speelminuten dit seizoen. Alleen invullen als de gebruiker erom vraagt.",
                },
                "focus": {
                    "type": "array",
                    "items": {"type": "string", "enum": list(ATTRIBUTE_LABELS)},
                    "description": "Eigenschappen die extra moeten meetellen.",
                },
                "formation": {"type": "string", "description": "Formatie van de club, bv. 3-5-2."},
            },
            "required": ["club"],
        },
    }
    replacement = {
        "name": "zoek_vervanger",
        "description": "Zoekt spelers op dezelfde positie die het meest lijken op één bepaalde speler (k dichtste buren).",
        "parameters": {
            "type": "object",
            "properties": {
                "player_name": {"type": "string", "description": "De naam van de speler die vervangen moet worden."},
                "max_age": max_age,
                "max_market_value": max_value,
            },
            "required": ["player_name"],
        },
    }
    bargains = {
        "name": "zoek_koopjes",
        "description": "Zoekt ondergewaardeerde spelers voor een club: een neuraal netwerk schat ze veel meer waard dan hun prijs.",
        "parameters": {
            "type": "object",
            "properties": {"club": club, "position": position, "max_age": max_age, "max_market_value": max_value},
            "required": ["club"],
        },
    }
    plan = {
        "name": "maak_transferplan",
        "description": "Zoekt de beste combinatie van spelers, één per positie, die samen binnen één budget past (genetisch algoritme).",
        "parameters": {
            "type": "object",
            "properties": {
                "club": club,
                "positions": {
                    "type": "array",
                    "items": {"type": "string", "enum": list(POSITION_LABELS)},
                    "description": "De posities, hoogstens 4, bv. [\"FB\", \"AM\", \"ST\"].",
                },
                "budget": {
                    "type": "integer",
                    "description": "Het totale budget in euro. Alleen invullen als de gebruiker een bedrag noemt.",
                },
                "max_age": max_age,
            },
            "required": ["club", "positions"],
        },
    }

    tools = []
    for definition in [search, replacement, bargains, plan]:
        tools.append({"type": "function", "function": definition})
    return tools


# --- De tools: wat mijn code doet (Act) ---


def check_arguments(arguments, clubs, leagues):
    """Controleert de argumenten van het model. Geeft een foutmelding terug, of None als alles klopt."""
    if "club" in arguments and arguments["club"] not in clubs:
        return "Onbekende club. Kies een club uit de lijst."
    if arguments.get("position") is not None and arguments["position"] not in POSITION_LABELS:
        return "Onbekende positie."
    if arguments.get("league") is not None and arguments["league"] not in leagues:
        return "Onbekende competitie."
    for name in ["max_age", "max_market_value", "min_minutes", "budget"]:
        value = arguments.get(name)
        if value is not None and (not isinstance(value, (int, float)) or value < 0):
            return name + " moet een positief getal zijn."
    if arguments.get("max_age") is not None and not MIN_AGE <= arguments["max_age"] <= MAX_AGE:
        return "max_age moet tussen " + str(MIN_AGE) + " en " + str(MAX_AGE) + " liggen."
    if arguments.get("budget") == 0:
        return "budget moet groter zijn dan 0."
    if arguments.get("focus") is not None:
        for attribute in arguments["focus"]:
            if attribute not in ATTRIBUTE_LABELS:
                return "Onbekende eigenschap in focus: " + attribute
    if arguments.get("formation") is not None and not is_valid_formation(arguments["formation"]):
        return "Ongeldige formatie. Gebruik bv. 3-5-2 (samen 10 spelers)."
    if arguments.get("positions") is not None:
        if len(arguments["positions"]) == 0 or len(arguments["positions"]) > 4:
            return "Kies 1 tot 4 posities."
        for position in arguments["positions"]:
            if position not in POSITION_LABELS:
                return "Onbekende positie: " + position
            if arguments["positions"].count(position) > 1:
                return "Elke positie mag maar één keer in het plan."
    return None


def short_player(player):
    """Alleen wat het model nodig heeft om te antwoorden: zo blijft het bericht kort."""
    summary = {
        "naam": player["name"],
        "club": player["club"],
        "competitie": player["league"],
        "positie": player.get("position_label", player["position"]),
        "leeftijd": player["age"],
        "marktwaarde_eur": player["market_value_eur"],
    }
    if "score" in player:
        summary["score"] = player["score"]
    if "score_parts" in player:
        summary["tactiek"] = player["score_parts"]["tactic"]
        summary["speelstijl"] = player["score_parts"]["style"]
        summary["omgeving"] = player["score_parts"]["environment"]
    if "similarity" in player:
        summary["gelijkenis_procent"] = player["similarity"]
    summary["geschatte_waarde_eur"] = player["estimated_value"]
    return summary


def short_list(players):
    result = []
    place = 1
    for player in players[:RESULTS_FOR_MODEL]:
        summary = short_player(player)
        summary["plaats"] = place
        result.append(summary)
        place = place + 1
    return result


def run_tool(name, arguments, players, clubs, leagues):
    """Act: voert de gekozen tool uit en geeft een kort resultaat voor het model.

    Elk resultaat heeft "aantal_gevonden", of "fout" als er iets mis is.
    """
    for key in REQUIRED_ARGUMENTS.get(name, []):
        if key not in arguments:
            return {"fout": "Het argument " + key + " ontbreekt."}

    error = check_arguments(arguments, clubs, leagues)
    if error is not None:
        return {"fout": error}

    if name == "zoek_spelers":
        result = recommend_for_club(
            players,
            clubs,
            arguments["club"],
            position=arguments.get("position"),
            league=arguments.get("league"),
            max_age=arguments.get("max_age"),
            max_market_value=arguments.get("max_market_value"),
            min_minutes=arguments.get("min_minutes", 0),
            limit=RESULTS_FOR_MODEL,
            focus=arguments.get("focus"),
            formation=arguments.get("formation"),
        )
        return {
            "aantal_gevonden": result["total_matching"],
            "formatie": result["club"]["formation"],
            "budget_club_eur": result["club"]["budget"],
            "spelers": short_list(result["recommendations"]),
        }

    if name == "zoek_vervanger":
        found = knn.search_players(players, arguments["player_name"], 1)
        if len(found) == 0:
            return {"fout": "Speler niet gevonden. Controleer de naam."}
        # Het id onthouden: het dashboard heeft het nodig om dezelfde vervangers te tonen.
        arguments["player_id"] = found[0]["id"]
        arguments["player_name"] = found[0]["name"]
        result = knn.find_replacements(
            players, found[0]["id"], RESULTS_FOR_MODEL, arguments.get("max_age"), arguments.get("max_market_value")
        )
        return {
            "speler": short_player(result["player"]),
            "aantal_gevonden": len(result["replacements"]),
            "spelers": short_list(result["replacements"]),
        }

    if name == "zoek_koopjes":
        result = find_bargains(
            players, clubs, arguments["club"], arguments.get("position"), arguments.get("max_age"),
            arguments.get("max_market_value"), 900, RESULTS_FOR_MODEL,
        )
        return {"aantal_gevonden": result["total_matching"], "spelers": short_list(result["recommendations"])}

    if name == "maak_transferplan":
        plan = transfer_plan.make_plan(
            players, clubs, arguments["club"], arguments["positions"], arguments.get("budget"), arguments.get("max_age")
        )
        if isinstance(plan, str):
            return {"fout": plan}
        return {
            "aantal_gevonden": len(plan["players"]),
            "budget_eur": plan["budget"],
            "binnen_budget": plan["within_budget"],
            "totale_kost_eur": plan["total_cost"],
            "spelers": short_list(plan["players"]),
        }

    return {"fout": "Onbekende tool: " + name}


# --- De agent-lus ---


def mention_first_player(reply, result):
    """Zorgt dat de nummer 1 van de lijst altijd in het antwoord staat, ook als het model hem vergeet."""
    first = result["spelers"][0]["naam"]
    last_name = first.split(" ")[-1]
    if reply is None:
        reply = ""
    if last_name not in reply:
        reply = "Nummer 1 in de lijst is " + first + ". " + reply
    return reply


def run_agent(message, history, filters, players, clubs, leagues):
    """De agent-lus: Sense -> Plan -> Act -> Learn.

    message: de nieuwe vraag van de gebruiker.
    history: de vorige berichten, bv. [{"role": "user", "content": "..."}, ...].
    filters: de filters die nu op het dashboard staan.

    Geeft het antwoord van de agent, de tool en de argumenten die hij koos, en
    een logboek van de stappen terug.
    """
    settings = get_settings()
    client = make_client(settings)
    tools = make_tools(sorted(clubs), leagues)
    steps = []

    # Sense: de instructies, het gesprek tot nu toe, de huidige filters en de nieuwe vraag.
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in history[-MAX_HISTORY:]:
        if item.get("role") in ["user", "assistant"]:
            messages.append({"role": item["role"], "content": str(item.get("content", ""))})
    question = "Huidige filters: " + json.dumps(filters, ensure_ascii=False) + "\n\nVraag: " + message
    messages.append({"role": "user", "content": question})
    steps.append({"stap": "Sense", "tekst": "Vraag gelezen, samen met de huidige filters."})

    chosen_tool = None
    chosen_arguments = None
    chosen_result = None
    for step in range(MAX_STEPS):
        # Plan: het model kiest een tool met argumenten.
        response = client.chat.completions.create(model=settings["model"], messages=messages, tools=tools)
        answer = response.choices[0].message

        # Geen tool nodig: het model antwoordt meteen (bv. op "dank je").
        if not answer.tool_calls:
            return {"reply": answer.content, "tool": None, "arguments": None, "steps": steps}

        # Gemini wil zijn antwoord ongewijzigd terug: er zit een "thought signature" in.
        messages.append(answer.model_dump(exclude_none=True))

        for call in answer.tool_calls:
            name = call.function.name
            arguments = {}
            given = json.loads(call.function.arguments)
            for key in given:
                if given[key] is not None:
                    arguments[key] = given[key]
            # Het minimum aantal minuten van het dashboard blijft gelden.
            if name == "zoek_spelers" and "min_minutes" not in arguments and "min_minutes" in filters:
                arguments["min_minutes"] = filters["min_minutes"]
            steps.append({"stap": "Plan", "tekst": name + " " + json.dumps(arguments, ensure_ascii=False)})

            # Act: mijn code voert de tool uit. Het dashboard kan maar 1 resultaat tonen.
            if chosen_tool is not None:
                result = {"fout": "Er is al een resultaat. Antwoord over dat resultaat."}
            else:
                result = run_tool(name, arguments, players, clubs, leagues)

            # Learn: kijken of het gelukt is.
            if "fout" in result:
                steps.append({"stap": "Learn", "tekst": "Fout: " + result["fout"]})
            elif result["aantal_gevonden"] == 0:
                steps.append({"stap": "Learn", "tekst": "0 resultaten: een filter versoepelen."})
            else:
                steps.append({"stap": "Act", "tekst": str(result["aantal_gevonden"]) + " resultaten gevonden."})
                chosen_tool = name
                chosen_arguments = arguments
                chosen_result = result

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result, ensure_ascii=False),
            })

        if chosen_tool is not None:
            break

    # Niets gevonden na MAX_STEPS: stoppen en het aan de gebruiker vragen.
    if chosen_tool is None:
        steps.append({"stap": "Stop", "tekst": "Maximum aantal stappen bereikt."})
        return {
            "reply": "Ik vond geen goed resultaat. Kun je je vraag anders formuleren of een filter versoepelen?",
            "tool": None,
            "arguments": None,
            "steps": steps,
        }

    # Het eindantwoord, zonder nog een tool. Zo gaat het altijd over het resultaat dat het dashboard toont.
    response = client.chat.completions.create(
        model=settings["model"], messages=messages, tools=tools, tool_choice="none"
    )
    reply = mention_first_player(response.choices[0].message.content, chosen_result)
    return {"reply": reply, "tool": chosen_tool, "arguments": chosen_arguments, "steps": steps}
