import json
from datetime import datetime, timezone

from merkle import merkle_root
from sha256 import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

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
