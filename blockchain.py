import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from merkle import merkle_root
from sha256 import sha256


def hash_header(header):
    text = json.dumps(header, sort_keys=True, separators=(",", ":"))
    return sha256(text.encode("utf-8"))


def create_block(index, previous_hash, miner, records):
    records = list(records)
    header = {
        "index": index,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "previous_hash": previous_hash,
        "merkle_root": merkle_root(records),
        "miner": miner,
        "nonce": 0,
    }
    return {
        "header": header,
        "records": records,
        "hash": hash_header(header),
    }


def save_chain(path, chain):
    path = Path(path)
    text = json.dumps(chain, ensure_ascii=False, indent=2) + "\n"

    with TemporaryDirectory(dir=path.parent) as folder:
        temporary_path = Path(folder) / path.name
        temporary_path.write_text(text, encoding="utf-8")
        temporary_path.replace(path)


def load_chain(path, miner, genesis_message):
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        chain = {
            "blocks": [create_block(0, None, miner, [genesis_message])],
            "pending": [],
        }
        save_chain(path, chain)
        return chain

    return json.loads(text)


def find_nonce(header):
    nonce = 0

    while True:
        header["nonce"] = nonce
        digest = hash_header(header)

        if digest[:2] == "00":
            return digest

        nonce += 1


def mine_block(path, miner, genesis_message):
    chain = load_chain(path, miner, genesis_message)

    last_block = chain["blocks"][-1]
    new_index = last_block["header"]["index"] + 1
    prev_hash = last_block["hash"]

    reward = "reward -> " + miner + ": 50"
    records = [reward] + chain["pending"]

    block = create_block(new_index, prev_hash, miner, records)
    block["hash"] = find_nonce(block["header"])

    chain["blocks"].append(block)
    chain["pending"] = []
    save_chain(path, chain)

    return block


def verify_chain(chain):
    blocks = chain["blocks"]

    if len(blocks) == 0:
        return "Blockchain has no genesis block"

    prev_hash = None

    for i in range(len(blocks)):
        block = blocks[i]
        header = block["header"]

        if header["index"] != i:
            return "Block " + str(i) + ": wrong block number"

        if header["previous_hash"] != prev_hash:
            return "Block " + str(i) + ": wrong previous hash"

        records = block["records"]
        if len(records) == 0 or merkle_root(records) != header["merkle_root"]:
            return "Block " + str(i) + ": wrong Merkle root"

        digest = hash_header(header)
        if block["hash"] != digest:
            return "Block " + str(i) + ": wrong block hash"

        if i > 0 and digest[:2] != "00":
            return "Block " + str(i) + ": wrong proof of work"

        prev_hash = digest

    return "Blockchain is valid"