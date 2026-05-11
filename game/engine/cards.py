import random

SUITS = ["S", "H", "D", "C"]
SUIT_SYMBOLS = {"S": "Spades", "H": "Hearts", "D": "Diamonds", "C": "Clubs"}
RANKS = ["7", "8", "Q", "K", "10", "A", "9", "J"]
DISPLAY_RANKS = ["7", "8", "9", "10", "J", "Q", "K", "A"]

# Trick strength for 29 style ranking.
RANK_STRENGTH = {"J": 8, "9": 7, "A": 6, "10": 5, "K": 4, "Q": 3, "8": 2, "7": 1}
POINT_MAP = {"J": 3, "9": 2, "A": 1, "10": 1, "K": 0, "Q": 0, "8": 0, "7": 0}


def build_deck():
    return [{"suit": suit, "rank": rank} for suit in SUITS for rank in RANKS]


def shuffle_deck(deck):
    copied = list(deck)
    random.shuffle(copied)
    return copied


def card_id(card):
    return f"{card['rank']}-{card['suit']}"


def parse_card_id(card_value):
    rank, suit = card_value.split("-")
    return {"rank": rank, "suit": suit}
