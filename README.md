# TP Q-Learning + SPADE — Pierre–Feuille–Ciseaux

| Fichier | Étape |
|---|---|
| `game.py` | 1 — règles, `determine_winner`, `reward` |
| `opponents.py` | 2 et 3 — joueur aléatoire / séquentiel |
| `qlearning.py` | 4, 5, 6 — Q-table, mise à jour, ε-greedy, save/load |
| `simulation_locale.py` | 7 — tournoi sans SPADE (+ tableau de l'étape 9) |
| `messages.py`, `player.py`, `game_master.py` | 8 — agents SPADE, FSM, protocole |
| `run_tournoi.py` | 9 — expériences A et B en distribué |

## Lancer
    pip install -r requirements.txt
    python simulation_locale.py      # sans serveur XMPP
    python run_tournoi.py            # avec serveur XMPP

SPADE a besoin d'un serveur XMPP (Prosody/ejabberd local avec inscription
in-band activée, ou le serveur intégré de votre version de SPADE).
Adaptez `config.py` (domaine, JID, mots de passe).

## Protocole
1. GM → joueurs : `play_request` {round, phase}
2. joueurs → GM : `move` {round, move}
3. GM calcule le résultat
4. GM → joueurs : `result` {round, phase, your_move, opponent_move, outcome}
5. Q-Learning met à jour sa Q-table (phase `learning` seulement)
6. Q-Learning → GM : `ack` {round} — le GM attend cet ACK avant le tour suivant

## Analyse attendue
- Contre **Sequence** : l'état (dernier coup adverse) détermine entièrement le
  prochain coup → la Q-table converge, ~100 % de victoires en évaluation.
- Contre **Random** : aucune régularité exploitable → ~33 % victoires /
  ~33 % nuls / ~33 % défaites ; les valeurs Q restent proches de 0.
