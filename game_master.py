"""GameMasterAgent : coordination du tournoi par une FSM."""
from spade.agent import Agent
from spade.behaviour import FSMBehaviour, State

from game import determine_winner
from messages import (PLAY_REQUEST, MOVE, RESULT, ACK, LEARNING, EVALUATION,
                      make_msg, parse)

S_REQUEST, S_COLLECT, S_RESULT, S_WAIT_ACK, S_END = (
    "SEND_REQUEST", "COLLECT_MOVES", "SEND_RESULT", "WAIT_ACK", "END")
TIMEOUT = 10


class SendRequest(State):
    async def run(self):
        ag = self.agent
        ag.round += 1
        ag.phase = LEARNING if ag.round <= ag.n_learn else EVALUATION
        ag.moves = {}
        for jid in (ag.q_jid, ag.opp_jid):
            await self.send(make_msg(jid, PLAY_REQUEST, "request",
                                     round=ag.round, phase=ag.phase))
        self.set_next_state(S_COLLECT)


class CollectMoves(State):
    async def run(self):
        ag = self.agent
        while len(ag.moves) < 2:
            msg = await self.receive(timeout=TIMEOUT)
            if msg is None:
                print("[GM] Timeout en attente des coups")
                return self.set_next_state(S_END)
            mtype, body = parse(msg)
            if mtype == MOVE and body["round"] == ag.round:
                ag.moves[str(msg.sender).split("/")[0]] = body["move"]
        self.set_next_state(S_RESULT)


class SendResult(State):
    async def run(self):
        ag = self.agent
        mq, mo = ag.moves[ag.q_jid], ag.moves[ag.opp_jid]
        w = determine_winner(mq, mo)           # 1 = Q gagne, 2 = adversaire
        outcome_q = {1: "win", 0: "draw", 2: "loss"}[w]
        if ag.phase == EVALUATION:
            ag.stats[outcome_q] += 1
        await self.send(make_msg(ag.q_jid, RESULT, "inform", round=ag.round,
                                 phase=ag.phase, your_move=mq,
                                 opponent_move=mo, outcome=outcome_q))
        await self.send(make_msg(ag.opp_jid, RESULT, "inform", round=ag.round,
                                 phase=ag.phase, your_move=mo,
                                 opponent_move=mq,
                                 outcome={"win": "loss", "loss": "win",
                                          "draw": "draw"}[outcome_q]))
        self.set_next_state(S_WAIT_ACK)


class WaitAck(State):
    """Ne lance pas la partie suivante avant la fin de la mise à jour Q."""
    async def run(self):
        ag = self.agent
        while True:
            msg = await self.receive(timeout=TIMEOUT)
            if msg is None:
                print("[GM] Timeout en attente de l'ACK")
                return self.set_next_state(S_END)
            mtype, body = parse(msg)
            if mtype == ACK and body["round"] == ag.round:
                break
        self.set_next_state(S_REQUEST if ag.round < ag.total else S_END)


class End(State):
    async def run(self):
        n = self.agent.n_eval
        s = self.agent.stats
        s["win_rate"] = s["win"] / n
        s["success_rate"] = (s["win"] + s["draw"]) / n
        self.agent.done = True


class GameMasterAgent(Agent):
    def __init__(self, jid, password, q_jid, opp_jid, n_learn=200, n_eval=100):
        super().__init__(jid, password)
        self.q_jid, self.opp_jid = q_jid, opp_jid
        self.n_learn, self.n_eval = n_learn, n_eval
        self.total = n_learn + n_eval
        self.round, self.phase, self.moves = 0, LEARNING, {}
        self.stats = {"win": 0, "loss": 0, "draw": 0}
        self.done = False

    async def setup(self):
        fsm = FSMBehaviour()
        fsm.add_state(S_REQUEST, SendRequest(), initial=True)
        fsm.add_state(S_COLLECT, CollectMoves())
        fsm.add_state(S_RESULT, SendResult())
        fsm.add_state(S_WAIT_ACK, WaitAck())
        fsm.add_state(S_END, End())
        fsm.add_transition(S_REQUEST, S_COLLECT)
        fsm.add_transition(S_COLLECT, S_RESULT)
        fsm.add_transition(S_COLLECT, S_END)
        fsm.add_transition(S_RESULT, S_WAIT_ACK)
        fsm.add_transition(S_WAIT_ACK, S_REQUEST)
        fsm.add_transition(S_WAIT_ACK, S_END)
        self.add_behaviour(fsm)
