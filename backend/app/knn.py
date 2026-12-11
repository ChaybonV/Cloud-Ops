"""Vervanger zoeken met KNN, k dichtste buren (AI-vak, les 5).

Een club verliest een speler, of wil iemand zoals hem maar jonger of
goedkoper. Elke speler is een punt met een coördinaat per eigenschap. De
vervangers zijn de k spelers die het dichtst bij dat punt liggen.

Zoals in les 5:
1. Normalize: elke eigenschap schalen naar 0..1 met (waarde - min) / (max - min).
2. Distance: de euclidische afstand, de wortel van de som van (p[i] - q[i])².
3. Sorteren op afstand en de k dichtste nemen.
"""

import math

from app.position_tree import FEATURES
from app.recommender import POSITION_LABELS

GOALKEEPER_FEATURES = ["gk_diving", "gk_handling", "gk_kicking", "gk_positioning", "reactions"]


def features_for(position):
    if position == "GK":
        return GOALKEEPER_FEATURES
    return FEATURES


def find_min_max(players, features):
    """Zoekt per eigenschap de kleinste en de grootste waarde."""
    lows = []
    highs = []
    for name in features:
        values = []
        for player in players:
            values.append(player[name])
        lows.append(min(values))
        highs.append(max(values))
    return lows, highs


def normalize(player, features, lows, highs):
    """Schaalt de eigenschappen van één speler naar 0..1."""
    point = []
    for i in range(len(features)):
        point.append((player[features[i]] - lows[i]) / (highs[i] - lows[i]))
    return point


def distance(p, q):
    """Euclidische afstand: de wortel van de som van (p[i] - q[i])²."""
    total = 0
    for i in range(len(p)):
        total = total + (p[i] - q[i]) * (p[i] - q[i])
    return math.sqrt(total)


def get_distance(item):
    return item["distance"]


def find_replacements(players, player_id, k=5, max_age=None, max_market_value=None, min_minutes=0):
    """Geeft de k spelers op dezelfde positie die het meest op deze speler lijken.

    Geeft None terug als de speler niet bestaat.
    """
    target = None
    for player in players:
        if player["id"] == player_id:
            target = player
    if target is None:
        return None

    position = target["position"]
    features = features_for(position)

    # Alleen spelers op dezelfde positie, zonder de speler zelf, die aan de filters voldoen.
    group = []
    for player in players:
        if player["position"] == position:
            group.append(player)
    lows, highs = find_min_max(group, features)

    target_point = normalize(target, features, lows, highs)
    neighbours = []
    for player in group:
        if player["id"] == target["id"]:
            continue
        if max_age is not None and player["age"] > max_age:
            continue
        if max_market_value is not None and player["market_value_eur"] > max_market_value:
            continue
        if player["minutes"] < min_minutes:
            continue
        point = normalize(player, features, lows, highs)
        neighbours.append({"player": player, "distance": distance(target_point, point)})

    # Sorteren op afstand, de dichtste eerst, en de k eersten houden.
    neighbours.sort(key=get_distance)

    # De grootst mogelijke afstand: alle eigenschappen 1 verschillend. Zo maken we er een % van.
    largest = math.sqrt(len(features))
    replacements = []
    for item in neighbours[:k]:
        result = dict(item["player"])
        result["position_label"] = POSITION_LABELS[position]
        result["distance"] = round(item["distance"], 3)
        result["similarity"] = round((1 - item["distance"] / largest) * 100, 1)
        replacements.append(result)

    original = dict(target)
    original["position_label"] = POSITION_LABELS[position]
    return {"player": original, "replacements": replacements}


def search_players(players, text, limit=8):
    """Zoekt spelers op naam, voor het zoekvak 'vervanger voor ...'."""
    text = text.lower()
    found = []
    for player in players:
        if text in player["name"].lower():
            found.append({
                "id": player["id"],
                "name": player["name"],
                "club": player["club"],
                "position": player["position"],
                "position_label": POSITION_LABELS[player["position"]],
            })
            if len(found) == limit:
                break
    return found
