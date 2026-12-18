import json

from app import position_tree, value_model

# De paden naar de data, vanaf de map backend.
# De server start altijd vanuit die map (lokaal én in de Docker-container).
PLAYERS_FILE = "data/players.json"
MODELS_FILE = "data/models.json"

# Een speler is een koopje als het neurale netwerk hem zoveel keer meer waard schat.
BARGAIN_FACTOR = 1.5


def load_dataset():
    """Leest het volledige bestand: de spelers en de clubs."""
    file = open(PLAYERS_FILE, encoding="utf-8")
    dataset = json.load(file)
    file.close()
    return dataset


def load_players():
    """Geeft de lijst met spelers terug."""
    return load_dataset()["players"]


def load_clubs():
    """Geeft de clubs terug: clubnaam -> competitie, land en formatie."""
    return load_dataset()["clubs"]


def load_models():
    """Leest de getrainde modellen (gemaakt met scripts/train_models.py)."""
    file = open(MODELS_FILE, encoding="utf-8")
    models = json.load(file)
    file.close()
    return models


def add_model_predictions(players, models):
    """Voegt aan elke speler toe wat de modellen over hem zeggen.

    - advised_position: de positie volgens de beslissingsboom (doelmannen blijven doelman).
    - estimated_value: de marktwaarde volgens het neurale netwerk.
    - value_ratio: geschatte waarde / echte waarde. Vanaf 1,5 noemen we hem een koopje.
    """
    for player in players:
        if player["position"] == "GK":
            player["advised_position"] = "GK"
        else:
            player["advised_position"] = position_tree.predict(models["position_tree"], player)

        estimate = value_model.predict_value(models["value_model"], player)
        player["estimated_value"] = estimate
        player["value_ratio"] = round(estimate / player["market_value_eur"], 2)
        player["is_bargain"] = player["value_ratio"] >= BARGAIN_FACTOR
