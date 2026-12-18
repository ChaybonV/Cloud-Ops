"""De gepersonaliseerde aanbevelingen: elke club krijgt een eigen lijst.

De baseline (recommender.py) geeft elke club dezelfde lijst. Hier telt de club
mee, via drie onderdelen en een budget:

1. Tactiek (70%): de rolscore, maar met gewichten die passen bij de formatie
   van de club. Speelt een club met drie centrale verdedigers, dan moeten de
   spelers op de flank bv. meer lopen en meer voorzetten geven.
2. Speelstijl (20%): cosine similarity, zoals bij de recommenders uit het
   AI-vak (les 8). We vergelijken de vorm van het profiel van een speler met
   dat van de spelers die de club nu al heeft op die positie. De vorm, niet
   het niveau: waarin is hij sterker en waarin zwakker dan zijn eigen
   gemiddelde?
3. Omgeving (10%): speelde de speler al in de competitie van de club, of komt
   hij uit hetzelfde land? Dan is de kans groter dat hij zich snel aanpast.
   Een nieuwe omgeving is een kleiner risico, geen uitsluiting.

Elk onderdeel is een score van 0 tot 100. De gewichten 70/20/10 gaan over die
scores. In de praktijk liggen de tactiekscores van de kandidaten dicht bij
elkaar (meestal 70 tot 85), terwijl stijl en omgeving veel verder uiteenlopen.
Tactiek bepaalt dus vooral wie goed genoeg is; tussen spelers van een
vergelijkbaar niveau geven stijl en omgeving de doorslag. Gemeten bij vier
clubs: tactiek ± 35-40%, stijl ± 35-40%, omgeving ± 25% van de verschillen.

Budget: zonder maximale marktwaarde gebruiken we het budget van de club, het
gemiddelde van haar vijf duurste spelers. Een club koopt zelden iemand die
duurder is dan haar eigen sterkhouders.
"""

import math

from app.recommender import (
    ATTRIBUTE_LABELS,
    POSITION_LABELS,
    ROLE_PROFILES,
    get_market_value,
    passes_filters,
    recommend,
)

# De gewichten van de drie scores (samen 1). Omdat de tactiekscores dicht bij
# elkaar liggen, wegen stijl en omgeving in de rangschikking zwaarder door dan
# deze getallen doen vermoeden (zie de uitleg bovenaan).
TACTIC_WEIGHT = 0.7
STYLE_WEIGHT = 0.2
ENVIRONMENT_WEIGHT = 0.1

# Extra gewicht voor een eigenschap die de gebruiker (of de agent) belangrijk vindt.
FOCUS_BONUS = 0.15

# Het budget van een club = het gemiddelde van haar zoveel duurste spelers.
BUDGET_TOP_PLAYERS = 5

# Heeft een club niemand op een positie, dan vergelijken we met de positie die er
# het dichtst bij ligt. Bv. wingbacks staan in EA FC soms als vleugelspeler.
NEAREST_POSITION = {
    "GK": "GK",
    "CB": "DM",
    "FB": "W",
    "DM": "CM",
    "CM": "DM",
    "AM": "CM",
    "W": "FB",
    "ST": "AM",
}

# Andere rolprofielen bij drie centrale verdedigers (formaties die met 3 of 5 beginnen).
# De spelers op de flank zijn dan wingbacks: ze verdedigen én vallen aan.
THREE_AT_THE_BACK_PROFILES = {
    "CB": {
        "def_awareness": 0.2,
        "standing_tackle": 0.15,
        "interceptions": 0.15,
        "short_passing": 0.15,
        "heading_accuracy": 0.1,
        "strength": 0.1,
        "long_passing": 0.1,
        "pace": 0.05,
    },
    "FB": {
        "stamina": 0.25,
        "pace": 0.2,
        "crossing": 0.2,
        "short_passing": 0.15,
        "dribbling": 0.1,
        "standing_tackle": 0.1,
    },
    "W": {
        "pace": 0.2,
        "stamina": 0.2,
        "crossing": 0.2,
        "dribbling": 0.15,
        "ball_control": 0.15,
        "standing_tackle": 0.1,
    },
}

# Ander profiel voor een spits als de club met twee spitsen speelt (formatie eindigt op 2).
# Een spits speelt dan samen met een partner: kracht en samenspel tellen meer.
TWO_STRIKERS_PROFILE = {
    "finishing": 0.25,
    "positioning": 0.2,
    "strength": 0.15,
    "heading_accuracy": 0.1,
    "short_passing": 0.1,
    "composure": 0.1,
    "pace": 0.1,
}

# De eigenschappen waarmee we de speelstijl vergelijken.
GOALKEEPER_STYLE = ["gk_diving", "gk_handling", "gk_kicking", "gk_positioning", "reactions"]
OUTFIELD_STYLE = []
for attribute in ATTRIBUTE_LABELS:
    if not attribute.startswith("gk_"):
        OUTFIELD_STYLE.append(attribute)


# =============================================================================
# De club: formatie en budget
# =============================================================================


def describe_formation(formation):
    """Leest uit een formatie zoals '3-4-1-2' of '3-5-2 flat' hoeveel verdedigers en spitsen er zijn."""
    numbers = formation.split(" ")[0].split("-")
    return {"defenders": int(numbers[0]), "strikers": int(numbers[-1])}


def is_valid_formation(formation):
    """Een geldige formatie bestaat uit getallen met streepjes die samen 10 spelers geven, bv. '3-5-2'."""
    parts = formation.split("-")
    if len(parts) < 3:
        return False
    total = 0
    for part in parts:
        if not part.isdigit():
            return False
        total = total + int(part)
    return total == 10


def club_budget(players, club_name):
    """Het gemiddelde van de marktwaarde van de vijf duurste spelers van de club."""
    values = []
    for player in players:
        if player["club"] == club_name:
            values.append(player["market_value_eur"])
    if len(values) == 0:
        return None
    values.sort(reverse=True)
    top = values[:BUDGET_TOP_PLAYERS]
    return round(sum(top) / len(top), -5)


# =============================================================================
# 1. Tactiek: rolprofielen die passen bij de formatie
# =============================================================================


def formation_profile(position, formation, focus=None):
    """Geeft het rolprofiel van een positie, aangepast aan de formatie en de focus.

    focus is een lijst met eigenschappen die extra moeten meetellen, bv. ["vision"].
    """
    shape = describe_formation(formation)

    # Begin met het profiel van de baseline en vervang het als de formatie dat vraagt.
    profile = ROLE_PROFILES[position]
    if shape["defenders"] != 4 and position in THREE_AT_THE_BACK_PROFILES:
        profile = THREE_AT_THE_BACK_PROFILES[position]
    if shape["strikers"] == 2 and position == "ST":
        profile = TWO_STRIKERS_PROFILE

    # Een kopie, zodat we de originele profielen niet aanpassen.
    profile = dict(profile)

    # Focus: elke gekozen eigenschap krijgt extra gewicht.
    if focus is not None:
        allowed = style_attributes(position)
        for attribute in focus:
            if attribute in allowed:
                profile[attribute] = profile.get(attribute, 0) + FOCUS_BONUS

    # Alle gewichten delen door hun som, zodat ze weer optellen tot 1.
    total = sum(profile.values())
    for attribute in profile:
        profile[attribute] = profile[attribute] / total

    return profile


def tactic_score(player, profile):
    """De rolscore (0-100) met een aangepast profiel: som van waarde x gewicht."""
    parts = []
    for attribute in profile:
        parts.append(player[attribute] * profile[attribute])
    return round(sum(parts), 1)


# =============================================================================
# 2. Speelstijl: cosine similarity met de eigen spelers van de club
# =============================================================================


def style_attributes(position):
    if position == "GK":
        return GOALKEEPER_STYLE
    return OUTFIELD_STYLE


def position_averages(players):
    """Berekent per positie de gemiddelde waarde van elke eigenschap.

    Geeft bv. {"ST": {"pace": 74.2, "finishing": 71.8, ...}, "CB": {...}} terug.
    """
    averages = {}
    for position in POSITION_LABELS:
        group = []
        for player in players:
            if player["position"] == position:
                group.append(player)

        # Niemand op deze positie: dan valt er niets te berekenen.
        if len(group) == 0:
            continue

        averages[position] = {}
        for attribute in style_attributes(position):
            total = 0
            for player in group:
                total = total + player[attribute]
            averages[position][attribute] = total / len(group)
    return averages


def style_vector(player, position, averages):
    """De vorm van het profiel van een speler, bekeken op een bepaalde positie.

    Stap 1: per eigenschap het verschil met een gemiddelde speler op die positie.
    Stap 2: van elk verschil het gemiddelde verschil aftrekken (centreren).
    Zo blijft alleen over waarin hij relatief sterk of zwak is: zijn stijl.
    Zonder stap 2 zou een topspeler op alles "sterker" zijn en op elke
    andere topspeler lijken.
    """
    vector = []
    for attribute in style_attributes(position):
        vector.append(player[attribute] - averages[position][attribute])

    mean = sum(vector) / len(vector)
    centred = []
    for value in vector:
        centred.append(value - mean)
    return centred


def cosine(a, b):
    """cos = (a · b) / (‖a‖ · ‖b‖), zoals in het AI-vak. 1 = zelfde richting, -1 = tegengesteld."""
    product = 0
    norm_a = 0
    norm_b = 0
    for i in range(len(a)):
        product = product + a[i] * b[i]
        norm_a = norm_a + a[i] * a[i]
        norm_b = norm_b + b[i] * b[i]
    if norm_a == 0 or norm_b == 0:
        return 0
    return product / (math.sqrt(norm_a) * math.sqrt(norm_b))


def club_style(players, club_name, position, averages):
    """De gemiddelde stijl van de spelers die de club nu heeft op die positie.

    Heeft de club niemand op die positie, dan nemen we de positie die er het
    dichtst bij ligt. Is er dan nog niemand, dan geven we None terug.
    """
    for look_at in [position, NEAREST_POSITION[position]]:
        vectors = []
        for player in players:
            if player["club"] == club_name and player["position"] == look_at:
                vectors.append(style_vector(player, position, averages))
        if len(vectors) > 0:
            # Per eigenschap het gemiddelde van alle spelers van de club.
            result = []
            for i in range(len(vectors[0])):
                total = 0
                for vector in vectors:
                    total = total + vector[i]
                result.append(total / len(vectors))
            return result
    return None


def style_score(player, position, club_vector, averages):
    """Hoe goed de stijl van de speler past bij de club, van 0 tot 100.

    Cosine geeft een getal van -1 tot 1; dat zetten we om naar 0 tot 100.
    Kennen we de stijl van de club op die positie niet, dan is het neutraal: 50.
    """
    if club_vector is None:
        return 50.0
    similarity = cosine(style_vector(player, position, averages), club_vector)
    return round((similarity + 1) / 2 * 100, 1)


# =============================================================================
# 3. Omgeving: kent de speler de competitie of het land?
# =============================================================================


def environment_score(player, club):
    """100 als hij al in de competitie van de club speelde, 60 als hij uit hetzelfde land komt, anders 30.

    Een nieuwe omgeving is een risico, geen reden om iemand uit te sluiten: daarom nooit 0.
    """
    if club["league"] in player["leagues_played"]:
        return 100.0
    if player["nationality"] == club["country"]:
        return 60.0
    return 30.0


# =============================================================================
# Alles samen
# =============================================================================


def get_score(result):
    return result["score"]


def squad_summary(players, club_name):
    """Hoeveel spelers de club in de data heeft per positie, bv. {"GK": 2, "CB": 5, ...}."""
    summary = {}
    for code in POSITION_LABELS:
        summary[code] = 0
    for player in players:
        if player["club"] == club_name:
            summary[player["position"]] = summary[player["position"]] + 1
    return summary


def find_bargains(players, clubs, club_name, position=None, max_age=None, max_market_value=None, min_minutes=900, limit=10):
    """Koopjesradar: gepersonaliseerde kandidaten die het neurale netwerk veel meer waard schat dan hun prijs.

    Standaard minstens 900 minuten: een schatting voor iemand die bijna niet speelt, is onbetrouwbaar.
    """
    result = recommend_for_club(
        players, clubs, club_name, position, None, max_age, max_market_value, min_minutes, len(players)
    )
    bargains = []
    for player in result["recommendations"]:
        if player["is_bargain"]:
            bargains.append(player)
    result["total_matching"] = len(bargains)
    result["recommendations"] = bargains[:limit]
    return result


def matches_position(player, position):
    """Speelt de speler op deze positie, of past hij er volgens de beslissingsboom (positie-advies)?"""
    if position is None:
        return True
    if player["position"] == position:
        return True
    return player.get("advised_position") == position


def recommend_for_club(
    players,
    clubs,
    club_name,
    position=None,
    league=None,
    max_age=None,
    max_market_value=None,
    min_minutes=0,
    limit=10,
    focus=None,
    formation=None,
    use_budget=True,
):
    """Gepersonaliseerd: filter de spelers en rangschik ze voor deze club.

    Geeft, net als de baseline, de aanbevelingen en het aantal spelers dat aan
    de filters voldoet. Per speler staat er ook op welke plaats hij in de
    baseline stond, zodat je het verschil ziet.

    formation: geeft de gebruiker zelf een formatie op (bv. "3-5-2"), dan
    gebruiken we die in plaats van de formatie uit de data.
    use_budget: zonder max_market_value het budget van de club gebruiken.
    """
    club = clubs[club_name]
    averages = position_averages(players)

    formation_from_data = True
    if formation is None:
        formation = club["formation"]
    else:
        formation_from_data = False

    # Stap 1: de plaats van elke speler in de baseline, precies zoals de baseline-kolom ze toont: met de filters van de gebruiker, zonder het budget van de club en met alle clubs.
    baseline = recommend(players, position, league, max_age, max_market_value, min_minutes, len(players))
    baseline_rank = {}
    rank = 1
    for player in baseline["recommendations"]:
        baseline_rank[player["id"]] = rank
        rank = rank + 1

    budget = club_budget(players, club_name)
    budget_used = False
    if use_budget and max_market_value is None and budget is not None:
        max_market_value = budget
        budget_used = True

    # Stap 2: filteren. Spelers van de club zelf raden we niet aan.
    candidates = []
    for player in players:
        if player["club"] == club_name:
            continue
        if not matches_position(player, position):
            continue
        if passes_filters(player, None, league, max_age, max_market_value, min_minutes):
            candidates.append(player)

    # Stap 3: per positie het profiel en de stijl van de club, één keer berekenen.
    profiles = {}
    club_vectors = {}
    for code in POSITION_LABELS:
        profiles[code] = formation_profile(code, formation, focus)
        club_vectors[code] = club_style(players, club_name, code, averages)

    # Stap 4: per speler de drie onderdelen en de totale score.
    # De rol is de gezochte positie, of anders zijn eigen positie.
    results = []
    for player in candidates:
        role = player["position"]
        if position is not None:
            role = position

        tactic = tactic_score(player, profiles[role])
        style = style_score(player, role, club_vectors[role], averages)
        environment = environment_score(player, club)
        total = TACTIC_WEIGHT * tactic + STYLE_WEIGHT * style + ENVIRONMENT_WEIGHT * environment

        result = dict(player)  # een kopie, zodat de originele data niet verandert
        result["role"] = role
        result["via_position_advice"] = role != player["position"]
        result["score"] = round(total, 1)
        result["score_parts"] = {"tactic": tactic, "style": style, "environment": environment}
        result["baseline_rank"] = baseline_rank.get(player["id"])
        results.append(result)

    # Stap 5: sorteren op de gepersonaliseerde score; bij gelijke score de goedkoopste eerst.
    results.sort(key=get_market_value)
    results.sort(key=get_score, reverse=True)

    # Stap 6: de beste spelers houden en de opbouw van hun tactiekscore toevoegen.
    recommendations = results[:limit]
    for result in recommendations:
        profile = profiles[result["role"]]
        result["position_label"] = POSITION_LABELS[result["role"]]
        result["score_breakdown"] = []
        for attribute in profile:
            result["score_breakdown"].append({
                "attribute": attribute,
                "label": ATTRIBUTE_LABELS[attribute],
                "value": result[attribute],
                "weight": round(profile[attribute], 3),
            })

    shape = describe_formation(formation)
    return {
        "squad": squad_summary(players, club_name),
        "club": {
            "name": club_name,
            "league": club["league"],
            "country": club["country"],
            "formation": formation,
            "formation_from_data": formation_from_data,
            "defenders": shape["defenders"],
            "strikers": shape["strikers"],
            "budget": budget,
            "budget_used": budget_used,
        },
        "total_matching": len(candidates),
        "recommendations": recommendations,
    }
