"""Étape 1 — Règles du jeu Pierre–Feuille–Ciseaux."""

PIERRE, FEUILLE, CISEAUX = "PIERRE", "FEUILLE", "CISEAUX"
MOVES = [PIERRE, FEUILLE, CISEAUX]

# clé bat valeur
BEATS = {PIERRE: CISEAUX, FEUILLE: PIERRE, CISEAUX: FEUILLE}


def determine_winner(move1, move2):
    """Retourne 1 (joueur 1 gagne), 2 (joueur 2 gagne) ou 0 (match nul)."""
    if move1 == move2:
        return 0
    return 1 if BEATS[move1] == move2 else 2


def reward(my_move, opp_move):
    """Étape 5 — Récompense du point de vue de 'my_move' : +1, 0 ou -1."""
    w = determine_winner(my_move, opp_move)
    return {1: 1, 0: 0, 2: -1}[w]


if __name__ == "__main__":
    for a in MOVES:
        for b in MOVES:
            print(f"{a:8} vs {b:8} -> {determine_winner(a, b)}")
