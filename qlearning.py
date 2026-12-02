"""Étapes 4, 5 et 6 — Modélisation, Q-Learning et stratégie ε-greedy."""
import json
import random

STATES = {"START": 0, "PIERRE": 1, "FEUILLE": 2, "CISEAUX": 3}
ACTIONS = {"PIERRE": 0, "FEUILLE": 1, "CISEAUX": 2}
ACTION_NAMES = {v: k for k, v in ACTIONS.items()}


class QLearner:
    def __init__(self, alpha=0.1, gamma=0.9, epsilon=1.0,
                 epsilon_min=0.05, epsilon_decay=0.98):
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        # 4 états x 3 actions, initialisés à 0
        self.q_table = [[0.0] * len(ACTIONS) for _ in STATES]

    # ---- Étape 6 : ε-greedy ----
    def choose_action(self, state, explore=True):
        """Retourne le nom de l'action. explore=False => epsilon effectif = 0."""
        eps = self.epsilon if explore else 0.0
        if random.random() < eps:
            # Exploration
            return random.choice(list(ACTIONS))
        # Exploitation (départage aléatoire des égalités)
        row = self.q_table[STATES[state]]
        best = max(row)
        candidates = [i for i, v in enumerate(row) if v == best]
        return ACTION_NAMES[random.choice(candidates)]

    # ---- Étape 5 : mise à jour ----
    def update(self, state, action, reward, next_state):
        s, a, s2 = STATES[state], ACTIONS[action], STATES[next_state]
        target = reward + self.gamma * max(self.q_table[s2])
        self.q_table[s][a] += self.alpha * (target - self.q_table[s][a])

    def decay_epsilon(self):
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

    # ---- Extension 6 : sauvegarde / rechargement ----
    def save(self, path):
        with open(path, "w") as f:
            json.dump({"q_table": self.q_table, "epsilon": self.epsilon}, f)

    def load(self, path):
        with open(path) as f:
            d = json.load(f)
        self.q_table, self.epsilon = d["q_table"], d["epsilon"]

    def print_q_table(self):
        print(f"{'État':8} " + " ".join(f"{a:>9}" for a in ACTIONS))
        for name, idx in STATES.items():
            print(f"{name:8} " + " ".join(f"{v:9.3f}" for v in self.q_table[idx]))
