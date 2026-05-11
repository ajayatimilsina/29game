import random

from .cards import RANK_STRENGTH
from .rules import PLAYERS, apply_bid, get_legal_cards, get_player_id, play_card, select_trump


def ai_bid_action(state, player_id):
    min_bid = max(17, state["highest_bid"] + 1)
    hand = state["hands"][player_id]
    strength = sum(RANK_STRENGTH[c["rank"]] for c in hand if c["rank"] in ["J", "9", "A", "10"])

    # Basic heuristic: stronger hands are more likely to bid.
    will_bid = strength >= 20 or (state["highest_bid"] < 20 and random.random() > 0.45)
    if will_bid and min_bid <= 29:
        bid = min(29, min_bid + (1 if strength > 24 else 0))
        return apply_bid(state, player_id, bid_value=bid, passed=False)
    return apply_bid(state, player_id, passed=True)


def ai_choose_trump(state, player_id):
    hand = state["hands"][player_id]
    suit_weight = {"S": 0, "H": 0, "D": 0, "C": 0}
    for card in hand:
        suit_weight[card["suit"]] += 1 + (0.4 * RANK_STRENGTH[card["rank"]])
    best_suit = max(suit_weight, key=suit_weight.get)
    return select_trump(state, player_id, best_suit)


def ai_choose_card(state, player_id):
    legal_cards = get_legal_cards(state, player_id)
    if not state["current_trick"]:
        # Lead with a moderate-strength card to avoid wasting highest too early.
        sorted_cards = sorted(legal_cards, key=lambda c: RANK_STRENGTH[c["rank"]])
        return sorted_cards[len(sorted_cards) // 2]

    # Prefer cheapest strong card when following trick.
    winning_candidate = sorted(legal_cards, key=lambda c: RANK_STRENGTH[c["rank"]], reverse=True)
    if winning_candidate:
        return winning_candidate[0] if random.random() > 0.5 else winning_candidate[-1]
    return random.choice(legal_cards)


def run_bot_turns(state):
    while True:
        if state["phase"] == "round_over":
            break

        current = get_player_id(state, state["current_turn"])
        if current == "P0":
            break

        if state["phase"] == "bidding":
            ai_bid_action(state, current)
            continue
        if state["phase"] == "select_trump":
            ai_choose_trump(state, current)
            continue
        if state["phase"] == "playing":
            card = ai_choose_card(state, current)
            play_card(state, current, f"{card['rank']}-{card['suit']}")
            continue
        break
