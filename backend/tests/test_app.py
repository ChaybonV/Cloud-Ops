# Uitvoeren in de map backend: python -m pytest

from fastapi.testclient import TestClient

from app import agent, knn, position_tree, transfer_plan, value_model
from app.main import app, clubs, leagues, models, players
from app.personalisation import (
    club_budget,
    cosine,
    describe_formation,
    environment_score,
    formation_profile,
    is_valid_formation,
    recommend_for_club,
    style_vector,
)
from app.recommender import ATTRIBUTE_LABELS, POSITION_LABELS, ROLE_PROFILES, recommend, role_score


# --- Deel 1: de logica (recommender.py) ---


def make_player(player_id, position, level):
    """Maakt een testspeler waarvan elke eigenschap gelijk is aan `level`."""
    player = {
        "id": player_id,
        "club": "Testclub",
        "position": position,
        "league": "Testliga",
        "nationality": "Testland",
        "leagues_played": ["Testliga"],
        "age": 24,
        "market_value_eur": 2_000_000,
        "minutes": 1800,
    }
    for attribute in ATTRIBUTE_LABELS:
        player[attribute] = level
    return player


st_weak = make_player("st-weak", "ST", 60)
st_weak["age"] = 21
st_weak["market_value_eur"] = 1_000_000

st_top = make_player("st-top", "ST", 90)
st_top["age"] = 30
st_top["market_value_eur"] = 40_000_000

st_sub = make_player("st-sub", "ST", 70)
st_sub["minutes"] = 200

cb_top = make_player("cb-top", "CB", 80)
cb_top["league"] = "Andere liga"

PLAYERS = [st_weak, st_top, st_sub, cb_top]


def get_ids(results):
    ids = []
    for player in results:
        ids.append(player["id"])
    return ids


def test_rolscore_is_het_gewogen_gemiddelde_van_het_rolprofiel():
    striker = make_player("st", "ST", 50)
    striker["finishing"] = 100

    # Afwerken weegt 0.3 bij een spits: 0.3 * 100 + 0.7 * 50 = 65.
    assert role_score(striker) == 65.0


def test_elke_positie_heeft_een_rolprofiel_met_totaalgewicht_1():
    for position in POSITION_LABELS:
        profile = ROLE_PROFILES[position]
        total_weight = sum(profile.values())
        assert round(total_weight, 5) == 1
        for attribute in profile:
            assert attribute in ATTRIBUTE_LABELS


def test_rangschikt_op_rolscore():
    result = recommend(PLAYERS)
    results = result["recommendations"]
    total = result["total_matching"]

    assert get_ids(results) == ["st-top", "cb-top", "st-sub", "st-weak"]
    assert total == 4
    assert results[0]["score"] == 90.0
    assert results[0]["position_label"] == "Spits"
    assert len(results[0]["score_breakdown"]) == len(ROLE_PROFILES["ST"])


def test_filtert_op_positie():
    results = recommend(PLAYERS, position="CB")["recommendations"]
    assert get_ids(results) == ["cb-top"]


def test_filtert_op_competitie():
    results = recommend(PLAYERS, league="Andere liga")["recommendations"]
    assert get_ids(results) == ["cb-top"]


def test_filtert_op_leeftijd():
    results = recommend(PLAYERS, max_age=21)["recommendations"]
    assert get_ids(results) == ["st-weak"]


def test_filtert_op_marktwaarde():
    results = recommend(PLAYERS, max_market_value=1_500_000)["recommendations"]
    assert get_ids(results) == ["st-weak"]


def test_filtert_op_minuten():
    results = recommend(PLAYERS, min_minutes=900)["recommendations"]
    assert "st-sub" not in get_ids(results)


def test_limit_beperkt_de_lijst_maar_niet_het_totaal():
    result = recommend(PLAYERS, limit=2)
    results = result["recommendations"]
    total = result["total_matching"]

    assert get_ids(results) == ["st-top", "cb-top"]
    assert total == 4


# --- Deel 2: de personalisatie (personalisation.py) ---


def test_leest_verdedigers_en_spitsen_uit_een_formatie():
    assert describe_formation("4-2-3-1") == {"defenders": 4, "strikers": 1}
    assert describe_formation("3-5-2 flat") == {"defenders": 3, "strikers": 2}


def test_controleert_of_een_formatie_geldig_is():
    assert is_valid_formation("3-5-2")
    assert is_valid_formation("4-2-3-1")
    assert not is_valid_formation("3-5-3")  # 11 spelers
    assert not is_valid_formation("drie-vijf-twee")
    assert not is_valid_formation("442")
    assert not is_valid_formation("0-5-5")


def test_profielen_per_formatie_tellen_op_tot_1():
    for formation in ["4-2-3-1", "3-4-1-2", "5-3-2"]:
        for position in POSITION_LABELS:
            profile = formation_profile(position, formation)
            assert round(sum(profile.values()), 5) == 1


def test_wingback_moet_meer_lopen_bij_drie_verdedigers():
    four_at_the_back = formation_profile("FB", "4-2-3-1")
    three_at_the_back = formation_profile("FB", "3-4-1-2")

    assert three_at_the_back["stamina"] > four_at_the_back["stamina"]


def test_focus_geeft_een_eigenschap_meer_gewicht():
    normal = formation_profile("AM", "4-2-3-1")
    creative = formation_profile("AM", "4-2-3-1", focus=["vision"])

    assert creative["vision"] > normal["vision"]
    assert round(sum(creative.values()), 5) == 1


def test_cosine_zelfde_en_tegengestelde_richting():
    assert round(cosine([1, 2, 3], [2, 4, 6]), 5) == 1
    assert round(cosine([1, -1], [-1, 1]), 5) == -1
    assert cosine([0, 0], [1, 2]) == 0


def test_omgeving_competitie_dan_land_dan_nieuw():
    club = {"league": "Jupiler Pro League", "country": "Belgium"}
    player = make_player("p", "ST", 70)

    player["leagues_played"] = ["Eredivisie", "Jupiler Pro League"]
    assert environment_score(player, club) == 100

    player["leagues_played"] = ["Eredivisie"]
    player["nationality"] = "Belgium"
    assert environment_score(player, club) == 60

    # Een nieuwe omgeving is een risico, geen uitsluiting: nooit 0.
    player["nationality"] = "Spain"
    assert environment_score(player, club) == 30


def test_speelstijl_kijkt_naar_de_vorm_niet_naar_het_niveau():
    average = make_player("gemiddeld", "ST", 60)
    better = make_player("overal-beter", "ST", 90)
    averages = {"ST": {}}
    for attribute in ATTRIBUTE_LABELS:
        averages["ST"][attribute] = 60

    # Overal even veel beter = geen eigen stijl: na het centreren blijft er niets over.
    for value in style_vector(better, "ST", averages):
        assert value == 0
    for value in style_vector(average, "ST", averages):
        assert value == 0


def test_budget_is_het_gemiddelde_van_de_vijf_duurste():
    squad = []
    values = [10, 8, 6, 4, 2, 1]
    for i in range(len(values)):
        player = make_player("p" + str(i), "CM", 70)
        player["club"] = "Budget FC"
        player["market_value_eur"] = values[i] * 1_000_000
        squad.append(player)

    # (10 + 8 + 6 + 4 + 2) / 5 = 6 miljoen; de zesde telt niet mee.
    assert club_budget(squad, "Budget FC") == 6_000_000


def make_style_test():
    """Twee clubs met een andere stijl van spits, en twee vrije spitsen om aan te raden."""
    fast_club_striker = make_player("snel-eigen", "ST", 70)
    fast_club_striker["club"] = "Snel FC"
    fast_club_striker["pace"] = 90
    fast_club_striker["strength"] = 50

    strong_club_striker = make_player("sterk-eigen", "ST", 70)
    strong_club_striker["club"] = "Sterk FC"
    strong_club_striker["pace"] = 50
    strong_club_striker["strength"] = 90

    fast_striker = make_player("snelle-spits", "ST", 70)
    fast_striker["pace"] = 85
    fast_striker["strength"] = 55

    strong_striker = make_player("sterke-spits", "ST", 70)
    strong_striker["pace"] = 55
    strong_striker["strength"] = 85

    players = [fast_club_striker, strong_club_striker, fast_striker, strong_striker]
    clubs = {
        "Snel FC": {"league": "Testliga", "country": "Testland", "formation": "4-2-3-1"},
        "Sterk FC": {"league": "Testliga", "country": "Testland", "formation": "4-2-3-1"},
    }
    return players, clubs


def test_elke_club_krijgt_een_eigen_lijst():
    players, clubs = make_style_test()

    for_fast_club = recommend_for_club(players, clubs, "Snel FC")["recommendations"]
    for_strong_club = recommend_for_club(players, clubs, "Sterk FC")["recommendations"]

    # Elke club krijgt eerst de spits die op zijn eigen spits lijkt.
    assert get_ids(for_fast_club)[0] == "snelle-spits"
    assert get_ids(for_strong_club)[0] == "sterke-spits"


def test_raadt_geen_eigen_spelers_aan_en_toont_de_baseline_plaats():
    players, clubs = make_style_test()

    result = recommend_for_club(players, clubs, "Sterk FC")
    ids = get_ids(result["recommendations"])

    assert "sterk-eigen" not in ids
    assert result["total_matching"] == 3
    for player in result["recommendations"]:
        assert player["baseline_rank"] >= 1
        assert set(player["score_parts"]) == {"tactic", "style", "environment"}


def test_baseline_plaats_klopt_met_de_baseline_lijst():
    baseline = recommend(players, "CB", None, 22, None, 900, len(players))
    places = {}
    for rank, player in enumerate(baseline["recommendations"], start=1):
        places[player["id"]] = rank

    result = recommend_for_club(players, clubs, "Como 1907", "CB", None, 22, None, 900, 10)
    assert result["club"]["budget_used"]
    for player in result["recommendations"]:
        if player["via_position_advice"]:
            assert player["baseline_rank"] is None
        else:
            assert player["baseline_rank"] == places[player["id"]]


# --- Deel 3: de API (main.py) ---

# De TestClient roept de API aan zonder dat de server moet draaien.
# Deze tests gebruiken de echte dataset uit data/players.json.
client = TestClient(app)


def test_geeft_de_baseline_aanbevelingen_terug():
    response = client.get("/api/recommendations")
    result = response.json()

    assert response.status_code == 200
    assert result["strategy"] == "role_score_baseline"
    assert result["personalized"] is False
    assert result["count"] == 10
    assert len(result["recommendations"]) == 10


def test_aanbevelingen_staan_van_hoge_naar_lage_score():
    result = client.get("/api/recommendations?limit=50").json()

    previous_score = 100
    for player in result["recommendations"]:
        assert player["score"] <= previous_score
        previous_score = player["score"]


def test_past_filters_uit_de_query_toe():
    url = "/api/recommendations?position=AM&max_age=23&max_market_value=5000000&min_minutes=900"
    result = client.get(url).json()

    assert result["count"] > 0
    for player in result["recommendations"]:
        assert player["position"] == "AM"
        assert player["age"] <= 23
        assert player["market_value_eur"] <= 5_000_000
        assert player["minutes"] >= 900


def test_limit_bepaalt_het_aantal_aanbevelingen():
    result = client.get("/api/recommendations?limit=3").json()

    assert result["count"] == 3
    assert result["total_matching"] > 3


def test_weigert_ongeldige_parameters():
    invalid_queries = [
        "limit=0",
        "limit=51",
        "position=XX",
        "league=Bestaat niet",
        "max_age=oud",
        "max_age=5",
        "max_age=-5",
        "max_age=51",
        "max_market_value=-1",
        "min_minutes=-1",
    ]
    for query in invalid_queries:
        response = client.get("/api/recommendations?" + query)
        assert response.status_code == 422


def test_geeft_de_keuzes_voor_de_filters():
    options = client.get("/api/options").json()

    assert "Jupiler Pro League" in options["leagues"]
    assert options["positions"]["AM"] == "Aanvallende middenvelder"
    assert "Union Saint-Gilloise" in options["clubs"]
    assert options["attributes"]["vision"] == "Spelinzicht"


def test_met_een_club_is_het_gepersonaliseerd():
    url = "/api/recommendations?club=Union Saint-Gilloise&position=AM&max_age=23"
    result = client.get(url).json()

    assert result["strategy"] == "club_personalised"
    assert result["personalized"] is True
    assert result["club"]["formation"] == "3-4-1-2"
    for player in result["recommendations"]:
        assert player["club"] != "Union Saint-Gilloise"
        # Gezocht als AM: zijn eigen positie, of AM volgens het positie-advies van de boom.
        assert player["role"] == "AM"
        assert player["position"] == "AM" or player["advised_position"] == "AM"


def test_zonder_maximum_geldt_het_budget_van_de_club():
    result = client.get("/api/recommendations?club=Juventus FC&limit=50").json()

    assert result["club"]["budget_used"] is True
    for player in result["recommendations"]:
        assert player["market_value_eur"] <= result["club"]["budget"]


def test_twee_clubs_krijgen_een_andere_lijst():
    filters = "&position=ST&max_market_value=6000000&min_minutes=900"
    union = client.get("/api/recommendations?club=Union Saint-Gilloise" + filters).json()
    brugge = client.get("/api/recommendations?club=Club Brugge KV" + filters).json()
    baseline = client.get("/api/recommendations?" + filters).json()

    assert get_ids(union["recommendations"]) != get_ids(brugge["recommendations"])
    assert get_ids(union["recommendations"]) != get_ids(baseline["recommendations"])


def test_weigert_een_onbekende_club_of_focus():
    assert client.get("/api/recommendations?club=Bestaat niet").status_code == 422
    assert client.get("/api/recommendations?focus=vision").status_code == 422
    url = "/api/recommendations?club=Union Saint-Gilloise&focus=vliegen"
    assert client.get(url).status_code == 422


def test_een_eigen_formatie_vervangt_die_uit_de_data():
    url = "/api/recommendations?club=Club Brugge KV&formation=3-5-2"
    result = client.get(url).json()

    assert result["club"]["formation"] == "3-5-2"
    assert result["club"]["formation_from_data"] is False
    assert client.get("/api/recommendations?club=Club Brugge KV&formation=9-9-9").status_code == 422


def test_dashboard_mag_een_vraag_naar_de_agent_sturen():
    # Voor een POST met JSON vraagt de browser eerst toestemming (een "preflight").
    headers = {
        "Origin": "http://localhost:8080",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "Content-Type",
    }
    response = client.options("/api/agent", headers=headers)

    assert response.status_code == 200
    assert "POST" in response.headers["access-control-allow-methods"]


def test_zoekt_spelers_op_naam():
    result = client.get("/api/players/search?q=barella").json()

    assert result["players"][0]["name"] == "Nicolò Barella"
    assert client.get("/api/players/search?q=b").status_code == 422


def test_vervangers_lijken_op_de_speler_en_volgen_de_filters():
    barella = client.get("/api/players/search?q=barella").json()["players"][0]
    url = "/api/replacements?player_id=" + barella["id"] + "&k=5&max_age=25&max_market_value=20000000"
    result = client.get(url).json()

    assert len(result["replacements"]) == 5
    previous = 100
    for player in result["replacements"]:
        assert player["id"] != barella["id"]
        assert player["position"] == "CM"
        assert player["age"] <= 25
        assert player["market_value_eur"] <= 20_000_000
        # De dichtste buur eerst: de gelijkenis daalt.
        assert player["similarity"] <= previous
        previous = player["similarity"]

    assert client.get("/api/replacements?player_id=bestaat-niet").status_code == 404


def test_koopjes_zijn_meer_waard_dan_hun_prijs():
    result = client.get("/api/bargains?club=Union Saint-Gilloise").json()

    assert len(result["recommendations"]) > 0
    for player in result["recommendations"]:
        assert player["estimated_value"] >= 1.5 * player["market_value_eur"]
        assert player["minutes"] >= 900


def test_transferplan_past_in_het_budget():
    url = "/api/transfer-plan?club=Union Saint-Gilloise&positions=FB,AM,ST&budget=12000000"
    plan = client.get(url).json()

    assert len(plan["players"]) == 3
    assert plan["within_budget"] is True
    assert plan["total_cost"] <= 12_000_000
    assert len(plan["history"]) == transfer_plan.GENERATIONS
    # Een genetisch algoritme wordt beter: de laatste generatie is minstens zo goed als de eerste.
    assert plan["history"][-1]["best"] >= plan["history"][0]["best"]

    too_many = "/api/transfer-plan?club=Union Saint-Gilloise&positions=FB,AM,ST,CB,GK&budget=12000000"
    assert client.get(too_many).status_code == 422


# --- Deel 4: de AI-modellen uit het AI-vak ---


def test_knn_afstand_is_euclidisch():
    # Zoals in les 5: wortel van (3² + 4²) = 5.
    assert knn.distance([0, 0], [3, 4]) == 5


def test_knn_normaliseert_naar_0_tot_1():
    point = knn.normalize({"pace": 75, "strength": 50}, ["pace", "strength"], [50, 50], [100, 100])
    assert point == [0.5, 0.0]


def test_gini_zuiver_en_gemengd():
    pure = [{"label": "ST"}, {"label": "ST"}]
    mixed = [{"label": "ST"}, {"label": "CB"}]

    assert position_tree.gini(pure) == 0
    assert position_tree.gini(mixed) == 0.5


def test_boom_vindt_de_beste_vraag():
    # Verdedigers hebben veel tackles, spitsen weinig: de boom moet op tackles knippen.
    samples = []
    for tackles in [80, 85, 90]:
        features = [50] * len(position_tree.FEATURES)
        features[position_tree.FEATURES.index("standing_tackle")] = tackles
        samples.append({"features": features, "label": "CB"})
    for tackles in [20, 25, 30]:
        features = [50] * len(position_tree.FEATURES)
        features[position_tree.FEATURES.index("standing_tackle")] = tackles
        samples.append({"features": features, "label": "ST"})

    best = position_tree.best_split(samples)
    assert position_tree.FEATURES[best["feature"]] == "standing_tackle"
    assert best["threshold"] == 55
    assert best["gain"] == 0.5


def test_getrainde_boom_doet_beter_dan_gokken():
    # 7 veldposities: gokken geeft ongeveer 1 op 7 juist.
    assert models["scores"]["tree_accuracy_test"] > 0.5


def test_neuron_met_sigmoid():
    assert value_model.sigmoid(0) == 0.5
    # Zoals de spam-mail uit les 7: sigmoid(3 * 0.8 + 2 * 1.2 - 3) = 0.858.
    assert round(value_model.neuron([3, 2], [0.8, 1.2], -3.0), 3) == 0.858


def test_een_trainstap_brengt_de_output_dichter_bij_het_doel():
    network = value_model.new_network(2, seed=1)
    before, hidden = value_model.forward(network, [0.5, 0.2])
    value_model.train_step(network, [0.5, 0.2], 1.0, 0.5)
    after, hidden = value_model.forward(network, [0.5, 0.2])

    assert after > before


def test_getraind_netwerk_doet_beter_dan_gokken():
    # Altijd het gemiddelde gokken zit een factor 3,8 naast; het netwerk veel minder.
    assert models["scores"]["value_error_factor_test"] < 2.5
    for player in players[:20]:
        assert player["estimated_value"] > 0


def test_genetisch_algoritme_kiest_het_beste_plan_binnen_budget():
    # Per positie 3 kandidaten; de duurste zijn het best, maar samen te duur.
    first = [
        {"id": "a1", "score": 90, "market_value_eur": 10},
        {"id": "a2", "score": 80, "market_value_eur": 5},
        {"id": "a3", "score": 50, "market_value_eur": 1},
    ]
    second = [
        {"id": "b1", "score": 90, "market_value_eur": 10},
        {"id": "b2", "score": 85, "market_value_eur": 5},
        {"id": "b3", "score": 50, "market_value_eur": 1},
    ]
    plan = transfer_plan.run([first, second], budget=10)

    # Beste combinatie die samen hoogstens 10 kost: a2 + b2 (80 + 85).
    assert get_ids(plan["players"]) == ["a2", "b2"]
    assert plan["within_budget"] is True


def test_te_duur_plan_krijgt_een_lagere_fitness():
    candidates = [[{"id": "a", "score": 80, "market_value_eur": 20}]]
    assert transfer_plan.calculate_fitness([0], candidates, budget=20) == 80
    assert transfer_plan.calculate_fitness([0], candidates, budget=10) < 80


# --- Deel 5: de tools van de agent (agent.py), zonder het taalmodel ---


def test_agent_zonder_sleutel_geeft_503(monkeypatch):
    # monkeypatch zet de sleutel tijdelijk leeg, alleen voor deze test.
    monkeypatch.setenv("AI_API_KEY", "")

    response = client.post("/api/agent", json={"message": "Een snelle spits"})
    assert response.status_code == 503


def test_agent_heeft_vier_tools():
    names = []
    for tool in agent.make_tools(sorted(clubs), leagues):
        names.append(tool["function"]["name"])
    assert names == ["zoek_spelers", "zoek_vervanger", "zoek_koopjes", "maak_transferplan"]


def test_tool_zoekt_gepersonaliseerd():
    arguments = {"club": "Union Saint-Gilloise", "position": "AM", "max_age": 23, "focus": ["vision"]}
    result = agent.run_tool("zoek_spelers", arguments, players, clubs, leagues)

    assert result["aantal_gevonden"] > 0
    assert len(result["spelers"]) <= agent.RESULTS_FOR_MODEL
    for player in result["spelers"]:
        assert player["leeftijd"] <= 23


def test_tools_vervanger_koopjes_en_transferplan():
    replacement = agent.run_tool("zoek_vervanger", {"player_name": "Barella"}, players, clubs, leagues)
    assert replacement["aantal_gevonden"] > 0

    bargains = agent.run_tool("zoek_koopjes", {"club": "Union Saint-Gilloise"}, players, clubs, leagues)
    assert bargains["aantal_gevonden"] > 0

    arguments = {"club": "Union Saint-Gilloise", "positions": ["FB", "ST"], "budget": 8_000_000}
    plan = agent.run_tool("maak_transferplan", arguments, players, clubs, leagues)
    assert plan["aantal_gevonden"] == 2


def test_tool_geeft_een_fout_bij_ongeldige_argumenten():
    wrong = [
        ("zoek_spelers", {"club": "Bestaat niet"}),
        ("zoek_spelers", {"club": "Union Saint-Gilloise", "position": "XX"}),
        ("zoek_spelers", {"club": "Union Saint-Gilloise", "focus": ["vliegen"]}),
        ("zoek_spelers", {"club": "Union Saint-Gilloise", "formation": "5-5-5"}),
        ("zoek_vervanger", {"player_name": "Bestaat Helemaal Niet"}),
        ("maak_transferplan", {"club": "Union Saint-Gilloise", "positions": [], "budget": 5}),
        ("maak_transferplan", {"club": "Union Saint-Gilloise", "positions": ["CB", "CB"], "budget": 5}),
        ("zoek_spelers", {"club": "Union Saint-Gilloise", "max_age": -5}),
        ("zoek_spelers", {"club": "Union Saint-Gilloise", "max_age": "jong"}),
        ("zoek_koopjes", {"club": "Union Saint-Gilloise", "max_market_value": -1}),
        # Een verplicht argument ontbreekt.
        ("zoek_spelers", {"position": "ST"}),
        ("zoek_koopjes", {}),
    ]
    for name, arguments in wrong:
        assert "fout" in agent.run_tool(name, arguments, players, clubs, leagues)


def test_agent_en_dashboard_tonen_dezelfde_nummer_1():
    tool = agent.run_tool(
        "zoek_koopjes", {"club": "Union Saint-Gilloise", "position": "ST", "max_market_value": 2_000_000},
        players, clubs, leagues,
    )
    url = "/api/bargains?club=Union Saint-Gilloise&position=ST&max_market_value=2000000"
    dashboard = client.get(url).json()

    assert tool["spelers"][0]["plaats"] == 1
    assert tool["spelers"][0]["naam"] == dashboard["recommendations"][0]["name"]


def test_nummer_1_staat_altijd_in_het_antwoord():
    result = {"spelers": [{"naam": "Nicolò Barella"}]}

    assert agent.mention_first_player("Barella past goed.", result) == "Barella past goed."
    assert agent.mention_first_player("Fred past goed.", result).startswith("Nummer 1 in de lijst is Nicolò Barella.")


def test_weigert_een_lege_of_te_lange_vraag(monkeypatch):
    monkeypatch.setenv("AI_API_KEY", "test")

    assert client.post("/api/agent", json={"message": "  "}).status_code == 422
    assert client.post("/api/agent", json={"message": "a" * 501}).status_code == 422


def test_transferplan_zonder_budget_gebruikt_het_clubbudget():
    club = club_budget(players, "Union Saint-Gilloise")
    plan = client.get("/api/transfer-plan?club=Union Saint-Gilloise&positions=FB,ST").json()

    assert plan["budget"] == club * 2
    assert plan["within_budget"] is True

    result = agent.run_tool("maak_transferplan", {"club": "Union Saint-Gilloise", "positions": ["ST"]}, players, clubs, leagues)
    assert result["budget_eur"] == club


def test_tool_meldt_0_spelers():
    arguments = {"club": "Union Saint-Gilloise", "max_age": 16, "max_market_value": 1}
    result = agent.run_tool("zoek_spelers", arguments, players, clubs, leagues)

    assert result["aantal_gevonden"] == 0


def test_dashboard_mag_de_api_aanroepen():
    response = client.get("/api/options", headers={"Origin": "http://localhost:8080"})

    assert response.headers["access-control-allow-origin"] == "*"


def test_onbekende_route_geeft_404():
    assert client.get("/bestaat-niet").status_code == 404
