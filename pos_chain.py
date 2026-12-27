import json
import os
import time

from sha256 import sha256
from merkle import merkle_root
from signature import sign, verify
from wallet import load_wallet, create_account
from transactions import build_utxo, create_faucet, validate_transaction

CHAIN_FILE = "chain-pos.json"
WALLET_FILE = "wallet.json"


def load_chain(path=CHAIN_FILE):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_chain(chain, path=CHAIN_FILE):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(chain, file, indent=4, ensure_ascii=False)


def make_system_tx(tx_type, address, amount, note, locked=False):
    output = {"address": address, "amount": amount}
    if locked:
        output["locked"] = True

    tx = {
        "type": tx_type,
        "inputs": [],
        "outputs": [output],
        "note": note,
        "timestamp": time.time()
    }
    tx["id"] = sha256(json.dumps(tx, sort_keys=True).encode("utf-8"))
    return tx


def hash_header(block):
    header = {
        "number": block["number"],
        "previous_hash": block["previous_hash"],
        "merkle_root": block["merkle_root"],
        "timestamp": block["timestamp"],
        "validator": block["validator"]
    }
    text = json.dumps(header, sort_keys=True)
    return sha256(text.encode("utf-8"))


def find_private_key(address, wallet_path):
    for account in load_wallet(wallet_path).values():
        if account["address"] == address:
            return account["private_key"]
    raise ValueError("Validator key not found")


def build_block(number, previous_hash, validator, transactions, wallet_path):
    if number == 0:
        validator = None

    ids = [tx["id"] for tx in transactions]
    block = {
        "number": number,
        "previous_hash": previous_hash,
        "merkle_root": merkle_root(ids),
        "timestamp": time.time(),
        "validator": validator,
        "transactions": transactions
    }
    block["hash"] = hash_header(block)
    block["signature"] = None

    if number > 0:
        private_key = find_private_key(validator, wallet_path)
        block["signature"] = sign(block["hash"], private_key)

    return block


def init_chain(chain_path=CHAIN_FILE, wallet_path=WALLET_FILE):
    if os.path.exists(chain_path):
        return load_chain(chain_path)

    wallet = load_wallet(wallet_path)
    if "Validator" in wallet:
        address = wallet["Validator"]["address"]
    else:
        address = create_account("Validator", wallet_path)

    genesis_tx = make_system_tx("genesis", address, 50, "Genesis", True)
    genesis = build_block(0, "0" * 64, None, [genesis_tx], wallet_path)

    chain = {"blocks": [genesis], "pending": []}
    save_chain(chain, chain_path)
    return chain


def get_stakes(blocks):
    stakes = {}
    for output in build_utxo(blocks).values():
        if output.get("locked", False):
            address = output["address"]
            stakes[address] = stakes.get(address, 0) + output["amount"]
    return stakes


def choose_validator(stakes, previous_hash, block_number):
    total = sum(stakes.values())
    if total <= 0:
        raise ValueError("No stake")

    seed = previous_hash + str(block_number)
    remainder = int(sha256(seed.encode("utf-8")), 16) % total

    collected = 0
    for address in sorted(stakes):
        collected = collected + stakes[address]
        if collected > remainder:
            return address


def validate_faucet(tx, blocks, pending):
    if tx["inputs"] != [] or len(tx["outputs"]) != 1:
        raise ValueError("Invalid faucet")

    address = tx["outputs"][0]["address"]
    if address == blocks[0]["transactions"][0]["outputs"][0]["address"]:
        raise ValueError("No faucet for the first validator")
    if tx["outputs"] != [{"address": address, "amount": 100}]:
        raise ValueError("Faucet must give 100")

    body = dict(tx)
    tx_id = body.pop("id")
    if sha256(json.dumps(body, sort_keys=True).encode("utf-8")) != tx_id:
        raise ValueError("Invalid transaction id")


    old = list(pending)
    for block in blocks:
        old = old + block["transactions"]

    for other in old:
        if other["type"] == "faucet" and other["outputs"][0]["address"] == address:
            raise ValueError("Faucet already used")


def validate_pending(tx, blocks, pending):
    if tx["type"] == "faucet":
        validate_faucet(tx, blocks, pending)
    elif tx["type"] in ("transfer", "stake", "unstake"):
        validate_transaction(tx, blocks, pending)
    else:
        raise ValueError("Transaction type not allowed: " + tx["type"])


def add_pending(tx, chain_path=CHAIN_FILE):
    chain = load_chain(chain_path)
    validate_pending(tx, chain["blocks"], chain["pending"])
    chain["pending"].append(tx)
    save_chain(chain, chain_path)


def register_account(name, chain_path=CHAIN_FILE, wallet_path=WALLET_FILE):
    load_chain(chain_path)
    address = create_account(name, wallet_path)
    add_pending(create_faucet(address), chain_path)
    return address


def create_block(chain_path=CHAIN_FILE, wallet_path=WALLET_FILE):
    chain = load_chain(chain_path)
    blocks = chain["blocks"]
    previous_hash = blocks[-1]["hash"]
    number = len(blocks)

    validator = choose_validator(get_stakes(blocks), previous_hash, number)

    transactions = []
    for tx in chain["pending"]:
        validate_pending(tx, blocks, transactions)
        transactions.append(tx)

    reward = make_system_tx("reward", validator, 10, "Block " + str(number))
    transactions.append(reward)

    block = build_block(number, previous_hash, validator,
                        transactions, wallet_path)
    blocks.append(block)
    chain["pending"] = []
    save_chain(chain, chain_path)
    return block

def check_tx_id(tx):
    body = dict(tx)
    tx_id = body.pop("id")
    if sha256(json.dumps(body, sort_keys=True).encode("utf-8")) != tx_id:
        raise ValueError("Invalid transaction id")


def verify_block(blocks, number):
    block = blocks[number]
    transactions = block["transactions"]


    if block["number"] != number:
        raise ValueError("Wrong block number")

    previous_hash = "0" * 64
    if number > 0:
        previous_hash = blocks[number - 1]["hash"]
    if block["previous_hash"] != previous_hash:
        raise ValueError("Wrong previous hash")

    ids = [tx["id"] for tx in transactions]
    if block["merkle_root"] != merkle_root(ids):
        raise ValueError("Wrong Merkle root")
    if block["hash"] != hash_header(block):
        raise ValueError("Wrong block hash")


    if number == 0:
        if block["validator"] is not None or block["signature"] is not None:
            raise ValueError("Genesis must be unsigned")
        if len(transactions) != 1 or transactions[0]["type"] != "genesis":
            raise ValueError("Genesis needs one genesis transaction")

        tx = transactions[0]
        check_tx_id(tx)
        address = tx["outputs"][0]["address"]
        expected = [{"address": address, "amount": 50, "locked": True}]
        if tx["inputs"] != [] or tx["outputs"] != expected:
            raise ValueError("Invalid genesis output")
        return


    before = blocks[:number]
    validator = choose_validator(get_stakes(before),
                                 block["previous_hash"], number)
    if block["validator"] != validator:
        raise ValueError("Wrong validator")

    e, n = validator.split(":")
    if not verify(block["hash"], block["signature"], (int(e), int(n))):
        raise ValueError("Invalid block signature")


    checked = []
    rewards = 0
    for tx in transactions:
        if tx["type"] == "reward":
            check_tx_id(tx)
            expected = [{"address": validator, "amount": 10}]
            if tx["inputs"] != [] or tx["outputs"] != expected:
                raise ValueError("Invalid reward")
            rewards += 1
        else:
            validate_pending(tx, before, checked)
        checked.append(tx)


    if rewards != 1:
        raise ValueError("Block needs exactly one reward")


def verify_chain(chain):
    blocks = chain.get("blocks", [])
    if not blocks:
        return "Block 0: Chain is empty"

    faucets = 0
    for number in range(len(blocks)):
        try:
            verify_block(blocks, number)
            for tx in blocks[number]["transactions"]:
                if tx["type"] == "faucet":
                    faucets += 1
        except Exception as error:
            return f"Block {number}: {error}"


    total = sum(output["amount"] for output in build_utxo(blocks).values())
    expected = 50 + 100 * faucets + 10 * (len(blocks) - 1)
    if total != expected:
        return f"Block {len(blocks) - 1}: Wrong total supply"

    return "Blockchain is valid"