"""Agent joueur : modes q_learner, random, sequence."""
from spade.agent import Agent
from spade.behaviour import CyclicBehaviour

from game import reward
from messages import (PLAY_REQUEST, MOVE, RESULT, ACK, LEARNING,
                      make_msg, parse)
from opponents import RandomPlayer, SequencePlayer
from qlearning import QLearner


class PlayerAgent(Agent):
    def __init__(self, jid, password, mode, gm_jid, **ql_params):
        super().__init__(jid, password)
        assert mode in ("q_learner", "random", "sequence")
        self.mode, self.gm_jid = mode, gm_jid
        self.brain = None
        if mode == "q_learner":
            self.brain = QLearner(**ql_params)
            self.state = "START"          # dernier coup de l'adversaire
            self.last_action = None
        elif mode == "random":
            self.strategy = RandomPlayer()
        else:
            self.strategy = SequencePlayer()

    class Play(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=1)
            if msg is None:
                return
            mtype, body = parse(msg)
            ag = self.agent

            if mtype == PLAY_REQUEST:
                if ag.mode == "q_learner":
                    explore = body["phase"] == LEARNING
                    move = ag.brain.choose_action(ag.state, explore=explore)
                    ag.last_action = move
                else:
                    move = ag.strategy.choose_move()
                await self.send(make_msg(ag.gm_jid, MOVE, "inform",
                                         round=body["round"], move=move))

            elif mtype == RESULT and ag.mode == "q_learner":
                opp_move = body["opponent_move"]
                if body["phase"] == LEARNING:
                    r = reward(ag.last_action, opp_move)
                    ag.brain.update(ag.state, ag.last_action, r, opp_move)
                    ag.brain.decay_epsilon()
                ag.state = opp_move       # S' devient l'état courant
                # Accusé de réception : mise à jour terminée
                await self.send(make_msg(ag.gm_jid, ACK, "inform",
                                         round=body["round"]))

    async def setup(self):
        self.add_behaviour(self.Play())
