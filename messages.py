"""Protocole : type (metadata) + corps JSON."""
import json
from spade.message import Message

PLAY_REQUEST = "play_request"   # GM -> joueurs : {round, phase}
MOVE = "move"                   # joueur -> GM : {round, move}
RESULT = "result"               # GM -> joueurs : {round, phase, your_move, opponent_move, outcome}
ACK = "ack"                     # Q-Learning -> GM : {round}

LEARNING, EVALUATION = "learning", "evaluation"


def make_msg(to, mtype, performative, **body):
    msg = Message(to=to)
    msg.set_metadata("type", mtype)
    msg.set_metadata("performative", performative)
    msg.body = json.dumps(body)
    return msg


def parse(msg):
    return msg.get_metadata("type"), json.loads(msg.body)
