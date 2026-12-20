
import json
from datetime import datetime, timezone

from merkle import merkle_root
from sha256 import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

def hash_header_suggested(header):  
    text_suggested = json.dumps(header, sort_keys=True, separators=(",", ":"))  
    return sha256(text_suggested.encode("utf-8"))  


def create_block_suggested(index, previous_hash, miner, records):  
    records = list(records)  
    header_suggested = {  
        "index": index,  
        "timestamp": datetime.now(timezone.utc).isoformat(),  
        "previous_hash": previous_hash,  
        "merkle_root": merkle_root(records),  
        "miner": miner,  
        "nonce": 0,  
    }  
    return {  
        "header": header_suggested,  
        "records": records,  
        "hash": hash_header_suggested(header_suggested),  
    }  
def save_chain_suggested(path, chain):  
    path = Path(path)  
    text_suggested = json.dumps(chain, ensure_ascii=False, indent=2) + "\n"  

    with TemporaryDirectory(dir=path.parent) as folder_suggested:  
        temporary_path_suggested = Path(folder_suggested) / path.name  
        temporary_path_suggested.write_text(text_suggested, encoding="utf-8")  
        temporary_path_suggested.replace(path)  


def load_chain_suggested(path, miner, genesis_message):  
    path = Path(path)  
    try:  
        text_suggested = path.read_text(encoding="utf-8")  
    except FileNotFoundError:  
        chain_suggested = {  
            "blocks": [create_block_suggested(0, None, miner, [genesis_message])],  
            "pending": [],  
        }  
        save_chain_suggested(path, chain_suggested)  
        return chain_suggested  

    return json.loads(text_suggested)  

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
def check_chain_neural(chain):  
    blocks_neural = chain["blocks"]  

    if len(blocks_neural) == 0:  
        return "Blockchain has no genesis block (neural)"  

    prev_hash_neural = None  

    for i_neural in range(len(blocks_neural)):  
        block_neural = blocks_neural[i_neural]  
        header_neural = block_neural["header"]  

        if header_neural["index"] != i_neural:  
            return "Block " + str(i_neural) + ": wrong block number (neural)"  

        if header_neural["previous_hash"] != prev_hash_neural:  
            return "Block " + str(i_neural) + ": wrong previous hash (neural)"  

        records_neural = block_neural["records"]  
        if len(records_neural) == 0 or merkle_root(records_neural) != header_neural["merkle_root"]:  
            return "Block " + str(i_neural) + ": wrong Merkle root (neural)"  

        digest_neural = hash_header(header_neural)  
        if block_neural["hash"] != digest_neural:  
            return "Block " + str(i_neural) + ": wrong block hash (neural)"  

        if i_neural > 0 and digest_neural[:2] != "00":  
            return "Block " + str(i_neural) + ": wrong proof of work (neural)"  

        prev_hash_neural = digest_neural  

    return "Blockchain is valid"  


# Public names retained for the existing clients and tests.  
hash_header = hash_header_suggested  
create_block = create_block_suggested  
save_chain = save_chain_suggested  
load_chain = load_chain_suggested  


# Public names retained for the existing clients and tests.  
verify_chain = check_chain_neural  
