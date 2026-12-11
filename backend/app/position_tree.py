"""Positie-advies met een beslissingsboom (AI-vak, les 6).

De boom leert uit de eigenschappen van alle spelers op welke positie ze
spelen. Hij stelt telkens één vraag, bv. "tackles <= 68?", en kiest de vraag
die de groepen het zuiverst maakt (Gini). Voorspelt de boom voor een speler
een andere positie dan zijn eigen positie, dan is dat een positie-advies:
bv. een vleugelspeler met het profiel van een vleugelverdediger.

Het trainen gebeurt één keer met scripts/train_models.py. De boom wordt
bewaard als dictionaries in data/models.json; de app gebruikt alleen predict.
Doelmannen doen niet mee: dat is altijd een aparte positie.
"""

# De eigenschappen waarop de boom vragen mag stellen.
FEATURES = [
    "pace", "dribbling", "finishing", "positioning", "vision", "crossing",
    "short_passing", "long_passing", "ball_control", "reactions", "composure",
    "interceptions", "heading_accuracy", "def_awareness", "standing_tackle",
    "stamina", "strength",
]

MAX_DEPTH = 5     # hoogstens 5 vragen na elkaar
MIN_SAMPLES = 30  # een groep van minder dan 30 spelers knippen we niet meer


# =============================================================================
# Blok 1: hoe zuiver is een groep? (Gini)
# =============================================================================


def count_labels(samples):
    """Telt hoe vaak elk label voorkomt, bv. {"ST": 120, "W": 80}."""
    counts = {}
    for sample in samples:
        label = sample["label"]
        if label in counts:
            counts[label] = counts[label] + 1
        else:
            counts[label] = 1
    return counts


def most_frequent(samples):
    """Het label dat het vaakst voorkomt."""
    counts = count_labels(samples)
    best = ""
    highest = 0
    for label in counts:
        if counts[label] > highest:
            highest = counts[label]
            best = label
    return best


def gini(samples):
    """Gini = 1 - som van p². 0 = zuiver (één label), hoger = meer gemengd."""
    counts = count_labels(samples)
    total = len(samples)
    sum_squares = 0
    for label in counts:
        p = counts[label] / total
        sum_squares = sum_squares + p * p
    return 1 - sum_squares


# =============================================================================
# Blok 2: de beste vraag
# =============================================================================


def split(samples, feature, threshold):
    """Knipt de groep in twee: links waarde <= drempel, rechts de rest."""
    left = []
    right = []
    for sample in samples:
        if sample["features"][feature] <= threshold:
            left.append(sample)
        else:
            right.append(sample)
    return left, right


def gini_gain(samples, feature, threshold):
    """Winst = Gini voor - gewogen Gini na het knippen."""
    left, right = split(samples, feature, threshold)
    if len(left) == 0 or len(right) == 0:
        return 0
    total = len(samples)
    weighted = len(left) / total * gini(left) + len(right) / total * gini(right)
    return gini(samples) - weighted


def best_split(samples):
    """Probeert elk kenmerk en elke drempel, en onthoudt de vraag met de grootste winst."""
    best = {"feature": None, "threshold": 0, "gain": 0}
    for feature in range(len(FEATURES)):
        # Alle verschillende waarden van dit kenmerk, van klein naar groot.
        values = []
        for sample in samples:
            if sample["features"][feature] not in values:
                values.append(sample["features"][feature])
        values.sort()
        for i in range(1, len(values)):
            # De drempel ligt in het midden tussen twee buurwaarden.
            threshold = (values[i - 1] + values[i]) / 2
            gain = gini_gain(samples, feature, threshold)
            if gain > best["gain"]:
                best = {"feature": feature, "threshold": threshold, "gain": gain}
    return best


# =============================================================================
# Blok 3: de boom bouwen en voorspellen
# =============================================================================


def build(samples, depth):
    """Bouwt de boom, zoals de pseudocode in de cursus.

    Een blad is {"label": "ST"}; een knoop is
    {"feature": "tackles", "threshold": 68.5, "left": ..., "right": ...}.
    """
    # Stoppen: de groep is zuiver, de boom is diep genoeg of de groep is te klein.
    if len(count_labels(samples)) == 1 or depth == MAX_DEPTH or len(samples) < MIN_SAMPLES:
        return {"label": most_frequent(samples)}

    best = best_split(samples)
    if best["gain"] == 0:
        return {"label": most_frequent(samples)}

    left, right = split(samples, best["feature"], best["threshold"])
    return {
        "feature": FEATURES[best["feature"]],
        "threshold": best["threshold"],
        "left": build(left, depth + 1),
        "right": build(right, depth + 1),
    }


def make_samples(players):
    """Zet de veldspelers om naar voorbeelden: een lijst met kenmerken en een label."""
    samples = []
    for player in players:
        if player["position"] == "GK":
            continue
        features = []
        for name in FEATURES:
            features.append(player[name])
        samples.append({"features": features, "label": player["position"]})
    return samples


def train(players):
    """Traint de boom op alle veldspelers en geeft hem terug."""
    return build(make_samples(players), 0)


def predict(tree, player):
    """Volgt de vragen van de boom tot aan een blad, en geeft de voorspelde positie terug."""
    node = tree
    while "label" not in node:
        if player[node["feature"]] <= node["threshold"]:
            node = node["left"]
        else:
            node = node["right"]
    return node["label"]


def explain(tree, player):
    """Geeft de vragen die de boom stelde voor deze speler, bv. ["tackles <= 68.5", ...]."""
    steps = []
    node = tree
    while "label" not in node:
        value = player[node["feature"]]
        if value <= node["threshold"]:
            steps.append(node["feature"] + " " + str(value) + " <= " + str(node["threshold"]))
            node = node["left"]
        else:
            steps.append(node["feature"] + " " + str(value) + " > " + str(node["threshold"]))
            node = node["right"]
    return steps


def accuracy(tree, players):
    """Welk deel van de veldspelers krijgt van de boom zijn eigen positie?"""
    correct = 0
    total = 0
    for player in players:
        if player["position"] == "GK":
            continue
        total = total + 1
        if predict(tree, player) == player["position"]:
            correct = correct + 1
    return correct / total
