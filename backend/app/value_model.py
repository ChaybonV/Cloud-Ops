"""Koopjesradar met een neuraal netwerk (AI-vak, les 10 en les 7).

Het netwerk schat wat een speler waard zou moeten zijn, op basis van zijn
kwaliteit, leeftijd, speeltijd, productie en de competitie. Is de echte
marktwaarde veel lager dan de schatting, dan is de speler ondergewaardeerd:
een koopje. Dat is het idee van "Moneyball".

Het netwerk heeft 2 lagen, zoals in les 10:
inputs -> verborgen laag (sigmoid) -> één output (sigmoid).
Eén neuron is hetzelfde als logistische regressie uit les 7.

De output van een sigmoid ligt tussen 0 en 1. Daarom leert het netwerk niet de
marktwaarde zelf, maar de log10 van de marktwaarde, geschaald naar 0..1. Met
log10 is het verschil tussen 1 en 2 miljoen even belangrijk als tussen 10 en
20 miljoen.

Het trainen gebeurt één keer met scripts/train_models.py. De gewichten en de
schaal worden bewaard in data/models.json.
"""

import math
import random

from app.recommender import role_score

HIDDEN = 6  # aantal neuronen in de verborgen laag

# De namen van de inputs, in deze volgorde.
INPUTS = ["rolscore", "leeftijd", "minuten", "productie", "competitie"]


# =============================================================================
# De kenmerken van een speler (de inputs)
# =============================================================================


def league_levels(players):
    """Het niveau van elke competitie: de gemiddelde log10-marktwaarde van haar spelers."""
    totals = {}
    counts = {}
    for player in players:
        league = player["league"]
        totals[league] = totals.get(league, 0) + math.log10(player["market_value_eur"])
        counts[league] = counts.get(league, 0) + 1
    levels = {}
    for league in totals:
        levels[league] = totals[league] / counts[league]
    return levels


def raw_features(player, levels):
    """De ruwe kenmerken, nog niet geschaald."""
    # Doelpunten en assists per 90 minuten (hoogstens 1,5, zodat uitschieters niet alles bepalen).
    production = 0
    if player["minutes"] > 0:
        production = (player["goals"] + player["assists"]) / player["minutes"] * 90
    production = min(production, 1.5)
    return [role_score(player), player["age"], player["minutes"], production, levels[player["league"]]]


def target(player):
    return math.log10(player["market_value_eur"])


def scale(value, low, high):
    """Min-max-normalisatie zoals in les 5: (waarde - min) / (max - min)."""
    return (value - low) / (high - low)


# =============================================================================
# Het netwerk (les 10)
# =============================================================================


def sigmoid(z):
    return 1 / (1 + math.exp(-z))


def neuron(x, weights, bias):
    """z = bias + som van w[i] * x[i], daarna door de sigmoid."""
    z = bias
    for i in range(len(x)):
        z = z + weights[i] * x[i]
    return sigmoid(z)


def forward(network, x):
    """Inputs -> verborgen laag -> output. Geeft beide terug: de verborgen laag is nodig bij het trainen."""
    hidden = []
    for j in range(HIDDEN):
        hidden.append(neuron(x, network["w1"][j], network["b1"][j]))
    output = neuron(hidden, network["w2"], network["b2"])
    return output, hidden


def train_step(network, x, goal, eta):
    """Eén stap backpropagation (pseudocode cursus les 10).

    1  forward pass
    2  gradient van de output = (doel - output) * sigmoid-afgeleide
    3  per verborgen neuron de gradient, met de OUDE gewichten van laag 2
    4  laag 2 aanpassen
    5  laag 1 aanpassen
    """
    output, hidden = forward(network, x)
    gradient_output = (goal - output) * output * (1 - output)

    gradient_hidden = []
    for j in range(HIDDEN):
        gradient_hidden.append(gradient_output * network["w2"][j] * hidden[j] * (1 - hidden[j]))

    for j in range(HIDDEN):
        network["w2"][j] = network["w2"][j] + eta * gradient_output * hidden[j]
    network["b2"] = network["b2"] + eta * gradient_output

    for j in range(HIDDEN):
        for i in range(len(x)):
            network["w1"][j][i] = network["w1"][j][i] + eta * gradient_hidden[j] * x[i]
        network["b1"][j] = network["b1"][j] + eta * gradient_hidden[j]


def new_network(inputs, seed):
    """Een netwerk met willekeurige gewichten tussen -1 en 1. Vaste seed = elke keer hetzelfde resultaat."""
    rnd = random.Random(seed)
    network = {"w1": [], "b1": [], "w2": [], "b2": rnd.uniform(-1, 1)}
    for j in range(HIDDEN):
        weights = []
        for i in range(inputs):
            weights.append(rnd.uniform(-1, 1))
        network["w1"].append(weights)
        network["b1"].append(rnd.uniform(-1, 1))
        network["w2"].append(rnd.uniform(-1, 1))
    return network


# =============================================================================
# Trainen en voorspellen
# =============================================================================


def make_model(players):
    """Bepaalt de schaal (min en max van elk kenmerk) op basis van alle spelers."""
    levels = league_levels(players)
    rows = []
    for player in players:
        rows.append(raw_features(player, levels))
    lows = []
    highs = []
    for i in range(len(INPUTS)):
        column = []
        for row in rows:
            column.append(row[i])
        lows.append(min(column))
        highs.append(max(column))
    targets = []
    for player in players:
        targets.append(target(player))
    return {
        "levels": levels,
        "lows": lows,
        "highs": highs,
        "target_low": min(targets),
        "target_high": max(targets),
        "network": None,
    }


def inputs_for(model, player):
    raw = raw_features(player, model["levels"])
    x = []
    for i in range(len(raw)):
        x.append(scale(raw[i], model["lows"][i], model["highs"][i]))
    return x


def train(model, players, epochs, eta, seed):
    """Traint het netwerk: elke epoch één keer TrainStap op elke speler, in een willekeurige volgorde."""
    rnd = random.Random(seed)
    data = []
    for player in players:
        goal = scale(target(player), model["target_low"], model["target_high"])
        data.append((inputs_for(model, player), goal))

    model["network"] = new_network(len(INPUTS), seed)
    for epoch in range(epochs):
        rnd.shuffle(data)
        for x, goal in data:
            train_step(model["network"], x, goal, eta)
    return model


def predict_value(model, player):
    """De geschatte marktwaarde in euro: de output van het netwerk terug omzetten van 0..1 naar euro."""
    output, hidden = forward(model["network"], inputs_for(model, player))
    log_value = model["target_low"] + output * (model["target_high"] - model["target_low"])
    return round(10 ** log_value, -4)


def average_error_factor(model, players):
    """Gemiddeld zit de schatting een factor ... naast de echte waarde (1,0 = perfect)."""
    total = 0
    for player in players:
        difference = abs(math.log10(predict_value(model, player)) - target(player))
        total = total + difference
    return 10 ** (total / len(players))
