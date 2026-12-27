from rsa import mod_exp
from sha256 import sha256


def hash_to_int(message):
    data = message.encode("utf-8")   # мәтін -> байттар
    hex_hash = sha256(data)          # оналтылық мәтін түріндегі хеш
    return int(hex_hash, 16)         # хеш -> бүтін сан


def sign(message, private_key):
    d, n = private_key
    number = hash_to_int(message)
    return mod_exp(number, d, n)     # жабық кілтпен қол қоямыз


def verify(message, signature, public_key):
    e, n = public_key
    number = hash_to_int(message)
    restored = mod_exp(signature, e, n)   # ашық кілтпен ашамыз
    return restored == number             # True немесе False