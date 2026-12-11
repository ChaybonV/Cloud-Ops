"""Transferplan met een genetisch algoritme (AI-vak, les 3).

De vraag: "Ik zoek een speler voor elk van deze posities en heb samen zoveel
budget. Welke combinatie is het beste?" Er zijn te veel combinaties om ze
allemaal te proberen, dus laten we een populatie van plannen evolueren.

- Chromosoom: één gekozen kandidaat per positie, bv. [3, 0, 7] = de 4e
  kandidaat voor de eerste positie, de 1e voor de tweede, de 8e voor de derde.
- Fitness: de som van de gepersonaliseerde scores. Te duur? Dan daalt de
  fitness, hoe meer over budget hoe lager.
- Elke generatie: de beste plannen blijven (elitisme), ouders worden gekozen
  met een roulettewiel (Selection), ze maken kinderen (Crossover) en soms
  verandert er een gen (Mutation). Zoals in les 3.
"""

import random

from app.personalisation import recommend_for_club

POPULATION_SIZE = 40
GENERATIONS = 60
ELITE = 5               # zoveel beste plannen gaan altijd mee naar de volgende generatie
CANDIDATES = 15         # zoveel kandidaten per positie


def plan_cost(plan, candidates):
    total = 0
    for i in range(len(plan)):
        total = total + candidates[i][plan[i]]["market_value_eur"]
    return total


def calculate_fitness(plan, candidates, budget):
    """De som van de scores. Over budget? Dan vermenigvuldigen met (budget / kost)³."""
    total = 0
    chosen = []
    for i in range(len(plan)):
        player = candidates[i][plan[i]]
        # Dezelfde speler twee keer kiezen (bij twee keer dezelfde positie) is geen geldig plan.
        if player["id"] in chosen:
            return 1
        chosen.append(player["id"])
        total = total + player["score"]

    cost = plan_cost(plan, candidates)
    if cost > budget:
        total = total * (budget / cost) ** 3
    return total


def initialize_population(candidates, rnd):
    """Willekeurige plannen: per positie een willekeurige kandidaat."""
    population = []
    for p in range(POPULATION_SIZE):
        plan = []
        for options in candidates:
            plan.append(rnd.randrange(len(options)))
        population.append(plan)
    return population


def selection(population, fitnesses, rnd):
    """Roulettewiel: hoe hoger de fitness, hoe groter de kans om gekozen te worden."""
    total = sum(fitnesses)
    value = rnd.uniform(0, total)
    current = 0
    for i in range(len(population)):
        current = current + fitnesses[i]
        if current >= value:
            return population[i]
    return population[-1]


def crossover(mother, father, rnd):
    """Knip beide plannen op dezelfde plaats en wissel de stukken: twee kinderen."""
    if len(mother) < 2:
        return list(mother), list(father)
    piece = rnd.randrange(1, len(mother))
    child1 = mother[:piece] + father[piece:]
    child2 = father[:piece] + mother[piece:]
    return child1, child2


def mutation(plan, candidates, rnd):
    """Elk gen heeft een kleine kans (1 / lengte) om een andere kandidaat te worden."""
    mutant = list(plan)
    for i in range(len(mutant)):
        if rnd.random() < 1 / len(mutant):
            mutant[i] = rnd.randrange(len(candidates[i]))
    return mutant


def run(candidates, budget, seed=7):
    """Laat de populatie evolueren en geeft het beste plan en het verloop per generatie terug.

    candidates: per positie een lijst kandidaten (dictionaries met score en marktwaarde).
    """
    rnd = random.Random(seed)
    population = initialize_population(candidates, rnd)
    history = []

    for generation in range(1, GENERATIONS + 1):
        fitnesses = []
        for plan in population:
            fitnesses.append(calculate_fitness(plan, candidates, budget))

        best = max(fitnesses)
        history.append({"generation": generation, "best": round(best, 1), "average": round(sum(fitnesses) / len(fitnesses), 1)})

        # Elitisme: de beste plannen gaan ongewijzigd door.
        ranked = []
        for i in range(len(population)):
            ranked.append({"plan": population[i], "fitness": fitnesses[i]})
        ranked.sort(key=get_fitness, reverse=True)
        new_population = []
        for item in ranked[:ELITE]:
            new_population.append(item["plan"])

        # De rest: kinderen van ouders uit het roulettewiel.
        while len(new_population) < POPULATION_SIZE:
            mother = selection(population, fitnesses, rnd)
            father = selection(population, fitnesses, rnd)
            child1, child2 = crossover(mother, father, rnd)
            new_population.append(mutation(child1, candidates, rnd))
            new_population.append(mutation(child2, candidates, rnd))
        population = new_population[:POPULATION_SIZE]

    # Het beste plan van de laatste generatie.
    best_plan = population[0]
    best_fitness = calculate_fitness(best_plan, candidates, budget)
    for plan in population:
        fitness = calculate_fitness(plan, candidates, budget)
        if fitness > best_fitness:
            best_plan = plan
            best_fitness = fitness

    chosen = []
    for i in range(len(best_plan)):
        chosen.append(candidates[i][best_plan[i]])
    return {
        "players": chosen,
        "total_cost": plan_cost(best_plan, candidates),
        "total_score": round(best_fitness, 1),
        "within_budget": plan_cost(best_plan, candidates) <= budget,
        "history": history,
    }


def get_fitness(item):
    return item["fitness"]


def make_plan(players, clubs, club_name, positions, budget, max_age=None, min_minutes=0):
    """Zoekt per positie de beste gepersonaliseerde kandidaten en laat het algoritme kiezen.

    Elke kandidaat past afzonderlijk in het budget. Geeft het plan terug, of een
    foutmelding (tekst) als er voor een positie geen kandidaten zijn.
    """
    candidates = []
    for position in positions:
        result = recommend_for_club(players, clubs, club_name, position, None, max_age, budget, min_minutes, CANDIDATES)
        if len(result["recommendations"]) == 0:
            return "Geen kandidaten voor positie " + position + " met deze filters."
        candidates.append(result["recommendations"])

    plan = run(candidates, budget)
    plan["positions"] = positions
    plan["budget"] = budget
    return plan
