from rsa import mod_exp
from sha256 import sha256


def hash_to_int(message):
    data = message.encode("utf-8")
    hex_hash = sha256(data)
    return int(hex_hash, 16)


def sign(message, private_key):
    d, n = private_key
    number = hash_to_int(message)
    return mod_exp(number, d, n)


def verify(message, signature, public_key):
    e, n = public_key
    number = hash_to_int(message)
    restored = mod_exp(signature, e, n)
    return restored == number