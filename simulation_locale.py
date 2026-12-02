"""Étape 7 (et base de l'étape 9) — Tournoi sans SPADE."""
import random
from game import reward
from opponents import make_opponent
from qlearning import QLearner


def run_tournament(opponent_kind, n_learn=200, n_eval=100, seed=None, **ql_params):
    if seed is not None:
        random.seed(seed)
    agent = QLearner(**ql_params)
    opp = make_opponent(opponent_kind)

    # --- Phase d'apprentissage ---
    state = "START"
    for _ in range(n_learn):
        action = agent.choose_action(state, explore=True)
        opp_move = opp.choose_move()
        r = reward(action, opp_move)
        next_state = opp_move                      # S' = coup actuel de l'adversaire
        agent.update(state, action, r, next_state)
        agent.decay_epsilon()
        state = next_state

    # --- Phase d'évaluation (epsilon = 0, Q-table figée) ---
    agent.epsilon = 0.0
    wins = losses = draws = 0
    for _ in range(n_eval):
        action = agent.choose_action(state, explore=False)
        opp_move = opp.choose_move()
        r = reward(action, opp_move)
        wins += r == 1
        losses += r == -1
        draws += r == 0
        state = opp_move

    return {"wins": wins, "losses": losses, "draws": draws,
            "win_rate": wins / n_eval,
            "success_rate": (wins + draws) / n_eval,
            "agent": agent}


def print_table(res_random, res_seq):
    rows = [("Victoires", "wins", "{}"), ("Défaites", "losses", "{}"),
            ("Matchs nuls", "draws", "{}"),
            ("Taux de victoire", "win_rate", "{:.0%}"),
            ("Taux de réussite", "success_rate", "{:.0%}")]
    print(f"\n{'Indicateur':20}{'Contre Random':>15}{'Contre Sequence':>17}")
    for label, key, fmt in rows:
        print(f"{label:20}{fmt.format(res_random[key]):>15}{fmt.format(res_seq[key]):>17}")


if __name__ == "__main__":
    r_rand = run_tournament("random")
    r_seq = run_tournament("sequence")
    print_table(r_rand, r_seq)
    print("\nQ-table finale contre Sequence :")
    r_seq["agent"].print_q_table()
    print("\nQ-table finale contre Random :")
    r_rand["agent"].print_q_table()
