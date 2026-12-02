"""Étapes 2 et 3 — Joueurs adversaires (aléatoire et séquentiel)."""
import random
from collections import Counter
from game import MOVES


class RandomPlayer:
    def __init__(self):
        self.moves = list(MOVES)

    def choose_move(self):
        return random.choice(self.moves)


class SequencePlayer:
    """PIERRE -> FEUILLE -> CISEAUX -> PIERRE -> ..."""

    def __init__(self):
        self.moves = list(MOVES)
        self.index = 0

    def choose_move(self):
        move = self.moves[self.index]
        self.index = (self.index + 1) % len(self.moves)
        return move


def make_opponent(kind):
    return {"random": RandomPlayer, "sequence": SequencePlayer}[kind]()


if __name__ == "__main__":
    p = RandomPlayer()
    print("Random x1000 :", Counter(p.choose_move() for _ in range(1000)))
    s = SequencePlayer()
    print("Sequence x10 :", [s.choose_move() for _ in range(10)])
