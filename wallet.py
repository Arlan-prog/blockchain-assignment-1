import json
import os

from rsa import generate_keys


def load_wallet(path):
    if not os.path.exists(path):
        return {}

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_wallet(path, wallet):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(wallet, file, indent=4, ensure_ascii=False)


def create_account(name, path):
    wallet = load_wallet(path)

    if name in wallet:
        raise ValueError("Мұндай аккаунт бар: " + name)

    public_key, private_key = generate_keys()
    e, n = public_key
    d, n = private_key
    address = str(e) + ":" + str(n)

    wallet[name] = {
        "address": address,
        "private_key": [d, n]
    }

    save_wallet(path, wallet)
    return address