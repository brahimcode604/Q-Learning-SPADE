"""Étape 9 — Lance les expériences A (sequence) et B (random) avec SPADE.

Usage : python run_tournoi.py
Prérequis : un serveur XMPP accessible, comptes de config.py créés
(auto_register=True tente de les créer si le serveur l'autorise).
"""
import asyncio
import spade

import config as C
from game_master import GameMasterAgent
from player import PlayerAgent


async def run_experiment(opp_mode):
    gm = GameMasterAgent(C.GM_JID, C.GM_PWD, C.Q_JID, C.OPP_JID,
                         C.N_LEARN, C.N_EVAL)
    q = PlayerAgent(C.Q_JID, C.Q_PWD, "q_learner", C.GM_JID)
    opp = PlayerAgent(C.OPP_JID, C.OPP_PWD, opp_mode, C.GM_JID)

    await q.start(auto_register=True)
    await opp.start(auto_register=True)
    await gm.start(auto_register=True)       # démarré en dernier

    while not gm.done:
        await asyncio.sleep(0.5)

    stats = dict(gm.stats)
    print(f"\n=== Q-Learning contre {opp_mode} ===")
    q.brain.print_q_table()
    await gm.stop(); await q.stop(); await opp.stop()
    return stats


async def main():
    res = {}
    for mode in ("random", "sequence"):
        res[mode] = await run_experiment(mode)

    print(f"\n{'Indicateur':20}{'Contre Random':>15}{'Contre Sequence':>17}")
    for label, key, fmt in [("Victoires", "win", "{}"), ("Défaites", "loss", "{}"),
                            ("Matchs nuls", "draw", "{}"),
                            ("Taux de victoire", "win_rate", "{:.0%}"),
                            ("Taux de réussite", "success_rate", "{:.0%}")]:
        print(f"{label:20}{fmt.format(res['random'][key]):>15}"
              f"{fmt.format(res['sequence'][key]):>17}")


if __name__ == "__main__":
    spade.run(main())
