"""Comptes XMPP (à adapter à votre serveur : Prosody/ejabberd local, ou `spade run`)."""
DOMAIN = "localhost"

GM_JID, GM_PWD = f"gamemaster@{DOMAIN}", "secret"
Q_JID, Q_PWD = f"qlearner@{DOMAIN}", "secret"
OPP_JID, OPP_PWD = f"opponent@{DOMAIN}", "secret"

N_LEARN = 200
N_EVAL = 100
