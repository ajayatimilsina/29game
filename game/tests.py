from django.test import TestCase

from .engine.rules import (
    apply_bid,
    finalize_round,
    get_legal_cards,
    get_team_of,
    new_round,
    play_card,
    select_trump,
)


class RulesEngineTests(TestCase):
    def test_new_round_deals_8_cards_each(self):
        state = new_round()
        self.assertEqual(len(state["hands"]["P0"]), 8)
        self.assertEqual(len(state["hands"]["P1"]), 8)
        self.assertEqual(len(state["hands"]["P2"]), 8)
        self.assertEqual(len(state["hands"]["P3"]), 8)

    def test_bid_resolution_to_trump_phase(self):
        state = new_round()
        state["bidding_turn"] = 0
        state["current_turn"] = 0
        apply_bid(state, "P0", bid_value=20, passed=False)
        apply_bid(state, "P1", passed=True)
        apply_bid(state, "P2", passed=True)
        apply_bid(state, "P3", passed=True)
        self.assertEqual(state["phase"], "select_trump")
        self.assertEqual(state["highest_bidder"], "P0")

    def test_follow_suit_rule(self):
        state = new_round()
        state["phase"] = "playing"
        state["trump_suit"] = "H"
        state["current_turn"] = 0
        state["current_trick"] = [{"player": "P1", "card": {"rank": "7", "suit": "S"}}]
        state["hands"]["P0"] = [{"rank": "8", "suit": "S"}, {"rank": "J", "suit": "H"}]
        legal = get_legal_cards(state, "P0")
        self.assertEqual(len(legal), 1)
        self.assertEqual(legal[0]["suit"], "S")

    def test_scoring_contract_success(self):
        state = new_round()
        state["highest_bidder"] = "P0"
        state["highest_bid"] = 18
        team = get_team_of(state, "P0")
        state["round_points"][str(team)] = 20
        state["round_points"][str(1 - team)] = 9
        finalize_round(state)
        self.assertEqual(state["winner_team"], team)
        self.assertEqual(state["match_score"][str(team)], 1)

    def test_random_teams_create_two_vs_two(self):
        state = new_round()
        teams = list(state["team_of"].values())
        self.assertEqual(teams.count(0), 2)
        self.assertEqual(teams.count(1), 2)

    def test_play_card_validation(self):
        state = new_round()
        state["phase"] = "playing"
        state["trump_suit"] = "D"
        state["current_turn"] = 0
        state["hands"]["P0"] = [{"rank": "9", "suit": "C"}]
        ok, _ = play_card(state, "P0", "9-C")
        self.assertTrue(ok)

    def test_select_trump_only_bid_winner(self):
        state = new_round()
        state["phase"] = "select_trump"
        state["highest_bidder"] = "P2"
        ok, _ = select_trump(state, "P0", "S")
        self.assertFalse(ok)

# Create your tests here.
