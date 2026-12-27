import json
import time

from sha256 import sha256
from signature import sign, verify

def create_faucet(address):
    transaction = {
        "type": "faucet",
        "inputs": [],
        "outputs": [
            {"address": address, "amount": 100}
        ],
        "note": "New account",
        "timestamp": time.time()
    }


    text = json.dumps(transaction, sort_keys=True)
    transaction["id"] = sha256(text.encode("utf-8"))

    return transaction
def build_utxo(blocks):
    utxo = {}

    for block in blocks:
        for tx in block["transactions"]:


            for item in tx["inputs"]:
                key = (item["tx_id"], item["output_index"])
                del utxo[key]


            for output_index, output in enumerate(tx["outputs"]):
                utxo[(tx["id"], output_index)] = output

    return utxo


def get_balance(address, blocks):
    balance = 0

    for output in build_utxo(blocks).values():
        if output["address"] == address:
            balance = balance + output["amount"]

    return balance

def select_inputs(address, amount, blocks):
    utxo = build_utxo(blocks)
    inputs = []
    total = 0

    for key, output in utxo.items():
        if output["address"] != address:
            continue

        if output.get("locked", False):
            continue

        tx_id, output_index = key
        inputs.append({"tx_id": tx_id, "output_index": output_index})
        total = total + output["amount"]

        if total >= amount:
            return inputs, total

    raise ValueError("Insufficient funds")
def unsigned_text(tx):
    inputs = []
    for item in tx["inputs"]:
        inputs.append({
            "tx_id": item["tx_id"],
            "output_index": item["output_index"]
        })

    data = {
        "type": tx["type"],
        "inputs": inputs,
        "outputs": tx["outputs"],
        "note": tx["note"],
        "timestamp": tx["timestamp"]
    }

    return json.dumps(data, sort_keys=True)


def check_amount(amount):
    if type(amount) is not int or amount <= 0:
        raise ValueError("Amount must be a positive integer")


def sign_transaction(tx_type, inputs, outputs, private_key, note=""):
    tx = {
        "type": tx_type,
        "inputs": inputs,
        "outputs": outputs,
        "note": note,
        "timestamp": time.time()
    }
    text = unsigned_text(tx)
    tx["id"] = sha256(text.encode("utf-8"))
    signature = sign(text, private_key)

    for item in tx["inputs"]:
        item["signature"] = signature

    return tx


def create_transfer(sender, receiver, amount, blocks, private_key, note=""):
    check_amount(amount)
    inputs, total = select_inputs(sender, amount, blocks)

    outputs = [{"address": receiver, "amount": amount}]
    if total > amount:
        outputs.append({"address": sender, "amount": total - amount})

    return sign_transaction("transfer", inputs, outputs, private_key, note)


def create_stake(address, amount, blocks, private_key):
    check_amount(amount)
    inputs, total = select_inputs(address, amount, blocks)

    outputs = [{"address": address, "amount": amount, "locked": True}]
    if total > amount:
        outputs.append({"address": address, "amount": total - amount})

    return sign_transaction("stake", inputs, outputs, private_key)


def create_unstake(address, tx_id, output_index, blocks, private_key):
    utxo = build_utxo(blocks)
    key = (tx_id, output_index)

    if key not in utxo or not utxo[key].get("locked", False):
        raise ValueError("Locked output not found")

    if utxo[key]["address"] != address:
        raise ValueError("Not the owner")

    inputs = [{"tx_id": tx_id, "output_index": output_index}]
    outputs = [{"address": address, "amount": utxo[key]["amount"]}]
    return sign_transaction("unstake", inputs, outputs, private_key)


def validate_transaction(tx, blocks, pending):
    tx_type = tx["type"]
    if tx_type not in ("transfer", "stake", "unstake"):
        raise ValueError("Unknown transaction type")

    if not tx["inputs"] or not tx["outputs"]:
        raise ValueError("Inputs and outputs are required")

    utxo = build_utxo(blocks)
    pending_keys = set()
    for other in pending:
        for item in other["inputs"]:
            pending_keys.add((item["tx_id"], item["output_index"]))

    text = unsigned_text(tx)
    seen = set()
    owner = None
    input_total = 0

    for item in tx["inputs"]:
        key = (item["tx_id"], item["output_index"])

        if key not in utxo:
            raise ValueError("Input not found or already spent")
        if key in seen:
            raise ValueError("Duplicate input")
        if key in pending_keys:
            raise ValueError("Input already pending")
        seen.add(key)

        previous = utxo[key]
        locked = previous.get("locked", False)

        if tx_type == "unstake" and not locked:
            raise ValueError("Unstake needs a locked input")
        if tx_type != "unstake" and locked:
            raise ValueError("Input is locked")

        if owner is None:
            owner = previous["address"]
        if previous["address"] != owner:
            raise ValueError("Inputs have different owners")

        e, n = owner.split(":")
        if not verify(text, item["signature"], (int(e), int(n))):
            raise ValueError("Invalid signature")

        input_total += previous["amount"]

    output_total = 0
    locked_count = 0
    for output in tx["outputs"]:
        check_amount(output["amount"])
        output_total += output["amount"]

        if type(output.get("locked", False)) is not bool:
            raise ValueError("Invalid locked value")
        if output.get("locked", False):
            locked_count += 1

        if tx_type != "transfer" and output["address"] != owner:
            raise ValueError("Output must return to the owner")

    if tx_type == "stake" and locked_count != 1:
        raise ValueError("Stake needs one locked output")
    if tx_type != "stake" and locked_count != 0:
        raise ValueError("Locked output is not allowed")

    if input_total != output_total:
        raise ValueError("Input and output totals do not match")
    if sha256(text.encode("utf-8")) != tx["id"]:
        raise ValueError("Invalid transaction id")

    if tx_type == "unstake":
        check_remaining_stake(tx, utxo, pending)

    return True


def check_remaining_stake(tx, utxo, pending):
    total = 0
    for output in utxo.values():
        if output.get("locked", False):
            total += output["amount"]


    for other in pending + [tx]:
        if other["type"] == "stake":
            for output in other["outputs"]:
                if output.get("locked", False):
                    total += output["amount"]
        elif other["type"] == "unstake":
            for item in other["inputs"]:
                total -= utxo[(item["tx_id"], item["output_index"])]["amount"]

    if total <= 0:
        raise ValueError("Cannot unstake the last stake")


def validate_transfer(tx, blocks, pending):
    if tx["type"] != "transfer":
        raise ValueError("Type must be transfer")
    return validate_transaction(tx, blocks, pending)