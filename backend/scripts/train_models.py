"""Traint de AI-modellen en bewaart ze in data/models.json.

Uitvoeren vanuit de map backend, na build_dataset.py:

    python scripts/train_models.py

1. De beslissingsboom (les 6): op welke positie past een speler?
2. Het neurale netwerk (les 10): wat zou een speler waard moeten zijn?

Eerst testen we elk model eerlijk: we trainen op 80% van de spelers en meten
op de 20% die het model nooit zag (zoals train_test_split in Data Science).
Daarna trainen we opnieuw op alle spelers en bewaren we dat model.
"""

import json
import random
import sys

# Zodat "from app..." werkt als je het script vanuit de map backend start.
sys.path.append(".")

from app import position_tree, value_model  # noqa: E402
from app.players import load_players  # noqa: E402

OUTPUT_FILE = "data/models.json"
SEED = 7          # vaste seed: elke keer hetzelfde resultaat
EPOCHS = 60       # hoe vaak het netwerk alle spelers ziet
LEARNING_RATE = 0.5


def train_test_split(players):
    """Schudt de spelers en geeft 80% om te trainen en 20% om te testen."""
    shuffled = list(players)
    random.Random(SEED).shuffle(shuffled)
    cut = int(len(shuffled) * 0.8)
    return shuffled[:cut], shuffled[cut:]


def main():
    players = load_players()
    train_set, test_set = train_test_split(players)

    # 1. Beslissingsboom: eerst eerlijk meten op de testset, dan trainen op iedereen.
    tree = position_tree.train(train_set)
    tree_accuracy = position_tree.accuracy(tree, test_set)
    print("Beslissingsboom, juist op de testset:", round(tree_accuracy * 100, 1), "%")
    tree = position_tree.train(players)

    # 2. Neuraal netwerk
    model = value_model.make_model(players)
    value_model.train(model, train_set, EPOCHS, LEARNING_RATE, SEED)
    error = value_model.average_error_factor(model, test_set)
    print("Neuraal netwerk, gemiddeld een factor", round(error, 2), "naast de echte waarde (testset)")
    model = value_model.train(model, players, EPOCHS, LEARNING_RATE, SEED)

    models = {
        "position_tree": tree,
        "value_model": model,
        "scores": {
            "tree_accuracy_test": round(tree_accuracy, 3),
            "value_error_factor_test": round(error, 2),
        },
    }
    file = open(OUTPUT_FILE, "w", encoding="utf-8")
    json.dump(models, file, ensure_ascii=False)
    file.close()
    print("Bewaard in", OUTPUT_FILE)


if __name__ == "__main__":
    main()
