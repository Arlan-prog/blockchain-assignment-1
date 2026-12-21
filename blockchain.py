import json
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from merkle import merkle_root
from sha256 import sha256


def hash_header(header):
    encoded = json.dumps(header, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256(encoded)


def create_block(index, previous_hash, miner, records):
    records = [*records]
    header = dict(
        index=index,
        timestamp=datetime.now(timezone.utc).isoformat(),
        previous_hash=previous_hash,
        merkle_root=merkle_root(records),
        miner=miner,
        nonce=0,
    )
    return dict(header=header, records=records, hash=hash_header(header))


def save_chain(path, chain):
    target = Path(path)
    content = f"{json.dumps(chain, ensure_ascii=False, indent=2)}\n"

    # Сначала пишем во временный файл, потом заменяем им основной
    with TemporaryDirectory(dir=target.parent) as folder:
        draft = Path(folder, target.name)
        draft.write_text(content, encoding="utf-8")
        draft.replace(target)


def load_chain(path, miner, genesis_message):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        genesis = create_block(0, None, miner, [genesis_message])
        chain = {"blocks": [genesis], "pending": []}
        save_chain(path, chain)
        return chain


def find_nonce(header):
    header["nonce"] = 0

    while not (digest := hash_header(header)).startswith("00"):
        header["nonce"] += 1

    return digest


def mine_block(path, miner, genesis_message):
    chain = load_chain(path, miner, genesis_message)
    last = chain["blocks"][-1]

    block = create_block(
        index=last["header"]["index"] + 1,
        previous_hash=last["hash"],
        miner=miner,
        records=[f"reward -> {miner}: 50", *chain["pending"]],
    )
    block["hash"] = find_nonce(block["header"])

    chain["blocks"].append(block)
    chain["pending"] = []
    save_chain(path, chain)

    return block


def verify_chain(chain):
    blocks = chain["blocks"]

    if not blocks:
        return "Blockchain has no genesis block"

    previous = None

    for number, block in enumerate(blocks):
        header, records = block["header"], block["records"]

        def error(reason):
            return f"Block {number}: wrong {reason}"

        if header["index"] != number:
            return error("block number")

        if header["previous_hash"] != previous:
            return error("previous hash")

        if not records or merkle_root(records) != header["merkle_root"]:
            return error("Merkle root")

        digest = hash_header(header)

        if block["hash"] != digest:
            return error("block hash")

        if number and not digest.startswith("00"):
            return error("proof of work")

        previous = digest

    return "Blockchain is valid"
