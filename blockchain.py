# Contains Codex-derived code. See PROMPTS.md for the source attribution.
import json
from datetime import datetime, timezone

from merkle import merkle_root
from sha256 import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

def hash_header_suggested(header):  # suggested
    text_suggested = json.dumps(header, sort_keys=True, separators=(",", ":"))  # suggested
    return sha256(text_suggested.encode("utf-8"))  # suggested


def create_block_suggested(index, previous_hash, miner, records):  # suggested
    records = list(records)  # suggested
    header_suggested = {  # suggested
        "index": index,  # suggested
        "timestamp": datetime.now(timezone.utc).isoformat(),  # suggested
        "previous_hash": previous_hash,  # suggested
        "merkle_root": merkle_root(records),  # suggested
        "miner": miner,  # suggested
        "nonce": 0,  # suggested
    }  # suggested
    return {  # suggested
        "header": header_suggested,  # suggested
        "records": records,  # suggested
        "hash": hash_header_suggested(header_suggested),  # suggested
    }  # suggested
def save_chain_suggested(path, chain):  # suggested
    path = Path(path)  # suggested
    text_suggested = json.dumps(chain, ensure_ascii=False, indent=2) + "\n"  # suggested

    with TemporaryDirectory(dir=path.parent) as folder_suggested:  # suggested
        temporary_path_suggested = Path(folder_suggested) / path.name  # suggested
        temporary_path_suggested.write_text(text_suggested, encoding="utf-8")  # suggested
        temporary_path_suggested.replace(path)  # suggested


def load_chain_suggested(path, miner, genesis_message):  # suggested
    path = Path(path)  # suggested
    try:  # suggested
        text_suggested = path.read_text(encoding="utf-8")  # suggested
    except FileNotFoundError:  # suggested
        chain_suggested = {  # suggested
            "blocks": [create_block_suggested(0, None, miner, [genesis_message])],  # suggested
            "pending": [],  # suggested
        }  # suggested
        save_chain_suggested(path, chain_suggested)  # suggested
        return chain_suggested  # suggested

    return json.loads(text_suggested)  # suggested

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


# Public names retained for the existing clients and tests.  # suggested
hash_header = hash_header_suggested  # suggested
create_block = create_block_suggested  # suggested
save_chain = save_chain_suggested  # suggested
load_chain = load_chain_suggested  # suggested
