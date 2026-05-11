import random

from .cards import POINT_MAP, RANK_STRENGTH, build_deck, card_id, parse_card_id, shuffle_deck

PLAYERS = ["P0", "P1", "P2", "P3"]
PLAYER_NAMES = {"P0": "You", "P1": "Bot 1", "P2": "Bot 2", "P3": "Bot 3"}
BID_OPTIONS = list(range(17, 30))


def create_random_teams():
    shuffled = list(PLAYERS)
    random.shuffle(shuffled)
    return {shuffled[0]: 0, shuffled[1]: 0, shuffled[2]: 1, shuffled[3]: 1}


def get_team_of(state, player_id):
    return int(state["team_of"][player_id])


def new_round(existing_match_score=None):
    deck = shuffle_deck(build_deck())
    hands = {pid: deck[index * 8 : (index + 1) * 8] for index, pid in enumerate(PLAYERS)}
    for pid in PLAYERS:
        hands[pid].sort(key=lambda c: (c["suit"], RANK_STRENGTH[c["rank"]]))
    bidder_start = random.randint(0, 3)

    return {
        "phase": "bidding",
        "players": PLAYERS,
        "player_names": PLAYER_NAMES,
        "team_of": create_random_teams(),
        "hands": hands,
        "bidding_turn": bidder_start,
        "highest_bid": 0,
        "highest_bidder": None,
        "passes": [],
        "trump_suit": None,
        "current_turn": bidder_start,
        "current_trick": [],
        "trick_history": [],
        "tricks_won": {"0": 0, "1": 0},
        "round_points": {"0": 0, "1": 0},
        "match_score": existing_match_score or {"0": 0, "1": 0},
        "messages": ["New round started. Bidding begins."],
        "winner_team": None,
    }


def get_player_id(state, index):
    return state["players"][index % 4]


def get_legal_cards(state, player_id):
    hand = state["hands"][player_id]
    if not state["current_trick"]:
        return hand
    lead_suit = state["current_trick"][0]["card"]["suit"]
    suit_cards = [card for card in hand if card["suit"] == lead_suit]
    return suit_cards if suit_cards else hand


def card_beats(current_best, challenger, lead_suit, trump_suit):
    best_suit = current_best["suit"]
    challenger_suit = challenger["suit"]
    best_is_trump = trump_suit and best_suit == trump_suit
    challenger_is_trump = trump_suit and challenger_suit == trump_suit

    if challenger_is_trump and not best_is_trump:
        return True
    if best_is_trump and not challenger_is_trump:
        return False

    if challenger_suit == best_suit:
        return RANK_STRENGTH[challenger["rank"]] > RANK_STRENGTH[current_best["rank"]]

    if challenger_suit == lead_suit and best_suit != lead_suit:
        return True
    return False


def resolve_trick(state):
    lead_suit = state["current_trick"][0]["card"]["suit"]
    trump_suit = state["trump_suit"]
    winning = state["current_trick"][0]

    for played in state["current_trick"][1:]:
        if card_beats(winning["card"], played["card"], lead_suit, trump_suit):
            winning = played

    winner = winning["player"]
    winner_team = get_team_of(state, winner)
    points = sum(POINT_MAP[item["card"]["rank"]] for item in state["current_trick"])
    state["round_points"][str(winner_team)] += points
    state["tricks_won"][str(winner_team)] += 1

    if len(state["trick_history"]) == 7:
        state["round_points"][str(winner_team)] += 1

    state["trick_history"].append(list(state["current_trick"]))
    state["current_trick"] = []
    state["current_turn"] = PLAYERS.index(winner)
    state["messages"].append(f"{PLAYER_NAMES[winner]} won the trick.")


def play_card(state, player_id, card_value):
    if state["phase"] != "playing":
        return False, "Round is not in play phase."
    current = get_player_id(state, state["current_turn"])
    if current != player_id:
        return False, "It is not your turn."

    hand = state["hands"][player_id]
    legal = get_legal_cards(state, player_id)
    card = parse_card_id(card_value)
    if not any(card == c for c in hand):
        return False, "Card not found in hand."
    if not any(card == c for c in legal):
        return False, "You must follow suit when possible."

    hand.remove(card)
    state["current_trick"].append({"player": player_id, "card": card})
    state["messages"].append(f"{PLAYER_NAMES[player_id]} played {card_id(card)}.")
    state["current_turn"] = (state["current_turn"] + 1) % 4

    if len(state["current_trick"]) == 4:
        resolve_trick(state)
        if len(state["trick_history"]) == 8:
            finalize_round(state)
    return True, "Card played."


def apply_bid(state, player_id, bid_value=None, passed=False):
    if state["phase"] != "bidding":
        return False, "Bidding is closed."
    current = get_player_id(state, state["bidding_turn"])
    if current != player_id:
        return False, "It is not your bidding turn."

    if passed:
        if player_id not in state["passes"]:
            state["passes"].append(player_id)
        state["messages"].append(f"{PLAYER_NAMES[player_id]} passed.")
    else:
        if bid_value is None or bid_value not in BID_OPTIONS:
            return False, "Invalid bid."
        min_bid = max(17, state["highest_bid"] + 1)
        if bid_value < min_bid:
            return False, f"Bid must be at least {min_bid}."
        state["highest_bid"] = bid_value
        state["highest_bidder"] = player_id
        if player_id in state["passes"]:
            state["passes"].remove(player_id)
        state["messages"].append(f"{PLAYER_NAMES[player_id]} bid {bid_value}.")

    active_players = [p for p in PLAYERS if p not in state["passes"]]
    if len(active_players) == 1 and state["highest_bidder"]:
        state["phase"] = "select_trump"
        state["current_turn"] = PLAYERS.index(state["highest_bidder"])
        state["messages"].append(f"{PLAYER_NAMES[state['highest_bidder']]} must select trump.")
        return True, "Bidding complete."

    state["bidding_turn"] = (state["bidding_turn"] + 1) % 4
    while get_player_id(state, state["bidding_turn"]) in state["passes"]:
        state["bidding_turn"] = (state["bidding_turn"] + 1) % 4
    state["current_turn"] = state["bidding_turn"]
    return True, "Bid action accepted."


def select_trump(state, player_id, suit):
    if state["phase"] != "select_trump":
        return False, "Trump cannot be selected now."
    if player_id != state["highest_bidder"]:
        return False, "Only winning bidder can select trump."
    if suit not in ["S", "H", "D", "C"]:
        return False, "Invalid trump suit."

    state["trump_suit"] = suit
    state["phase"] = "playing"
    state["current_turn"] = PLAYERS.index(state["highest_bidder"])
    state["messages"].append(f"Trump suit selected: {suit}.")
    return True, "Trump selected."


def finalize_round(state):
    bidder = state["highest_bidder"]
    bidder_team = get_team_of(state, bidder)
    opposing_team = 1 - bidder_team
    bidder_points = state["round_points"][str(bidder_team)]
    contract = state["highest_bid"]

    if bidder_points >= contract:
        state["match_score"][str(bidder_team)] += 1
        state["winner_team"] = bidder_team
        state["messages"].append(f"Team {bidder_team + 1} made the contract ({contract}).")
    else:
        state["match_score"][str(opposing_team)] += 1
        state["winner_team"] = opposing_team
        state["messages"].append(f"Team {bidder_team + 1} failed contract ({contract}).")
    state["phase"] = "round_over"


def serialize_for_client(state):
    return {
        "phase": state["phase"],
        "players": state["players"],
        "player_names": state["player_names"],
        "team_of": state["team_of"],
        "current_turn": get_player_id(state, state["current_turn"]),
        "bidding_turn": get_player_id(state, state["bidding_turn"]),
        "highest_bid": state["highest_bid"],
        "highest_bidder": state["highest_bidder"],
        "trump_suit": state["trump_suit"],
        "human_hand": [card_id(c) for c in state["hands"]["P0"]],
        "human_legal_cards": [card_id(c) for c in get_legal_cards(state, "P0")] if state["phase"] == "playing" and get_player_id(state, state["current_turn"]) == "P0" else [],
        "current_trick": [
            {"player": item["player"], "player_name": PLAYER_NAMES[item["player"]], "card": card_id(item["card"])}
            for item in state["current_trick"]
        ],
        "tricks_won": state["tricks_won"],
        "round_points": state["round_points"],
        "match_score": state["match_score"],
        "messages": state["messages"][-8:],
        "winner_team": state["winner_team"],
    }
