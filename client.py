# Contains Codex-derived code. See PROMPTS.md for the source attribution.
import json

from merkle import merkle_proof, verify_proof
import sys
from pathlib import Path

from blockchain import load_chain, mine_block, save_chain, verify_chain


CHAIN_PATH = Path(__file__).with_name("chain.json")
AUTHOR = "Akytuly Ardak"
GENESIS_MESSAGE = "assisted by Codex"  # suggested


def show_menu(miner, chain):
    print("=== My Blockchain === author: " + AUTHOR + " interface: automatic")
    print("Miner: " + miner + " | File: " + CHAIN_PATH.name + " | Blocks: " + str(len(chain["blocks"])))
    print("1. Add a record")
    print("2. Show waiting records")
    print("3. Mine")
    print("4. Verify")
    print("5. Show blocks and details")
    print("6. Merkle proof")
    print("0. Exit")


def add_record(miner):
    record = input("Record: ").strip()
    if record == "":
        return

    chain = load_chain(CHAIN_PATH, miner, GENESIS_MESSAGE)
    chain["pending"].append(record)
    save_chain(CHAIN_PATH, chain)


def show_pending(miner):
    chain = load_chain(CHAIN_PATH, miner, GENESIS_MESSAGE)

    if len(chain["pending"]) == 0:
        print("No waiting records")
    else:
        for record in chain["pending"]:
            print(record)


def mine(miner):
    block = mine_block(CHAIN_PATH, miner, GENESIS_MESSAGE)
    header = block["header"]

    print("Block: " + str(header["index"]) + " | Records: " + str(len(block["records"])))
    print("Merkle root: " + header["merkle_root"])
    print("Nonce: " + str(header["nonce"]))
    print("Hash: " + block["hash"])


def verify(miner):
    chain = load_chain(CHAIN_PATH, miner, GENESIS_MESSAGE)
    print(verify_chain(chain))
def auto_select_block(blocks):  # auto
    text = input("Block number: ")  # auto

    try:  # auto
        number = int(text)  # auto
    except ValueError:  # auto
        print("Enter a block number.")  # auto
        return None  # auto

    if number < 0 or number >= len(blocks):  # auto
        print("Block not found.")  # auto
        return None  # auto

    return blocks[number]  # auto


def auto_show_blocks(miner):  # auto
    chain = load_chain(CHAIN_PATH, miner, GENESIS_MESSAGE)  # auto
    blocks = chain["blocks"]  # auto

    for block in blocks:  # auto
        header = block["header"]  # auto
        print("Block " + str(header["index"]) + " | Miner: " + header["miner"] + " | Records: " + str(len(block["records"])))  # auto

    block = auto_select_block(blocks)  # auto
    if block is not None:  # auto
        print(json.dumps(block, ensure_ascii=False, indent=2))  # auto


def auto_merkle_proof(miner):  # auto
    chain = load_chain(CHAIN_PATH, miner, GENESIS_MESSAGE)  # auto
    blocks = chain["blocks"]  # auto

    block = auto_select_block(blocks)  # auto
    if block is None:  # auto
        return  # auto

    records = block["records"]  # auto
    for i in range(len(records)):  # auto
        print(str(i) + ". " + records[i])  # auto

    text = input("Record number: ")  # auto
    try:  # auto
        number = int(text)  # auto
    except ValueError:  # auto
        print("Enter a record number.")  # auto
        return  # auto

    if number < 0 or number >= len(records):  # auto
        print("Record not found.")  # auto
        return  # auto

    proof = merkle_proof(records, number)  # auto
    for side, sibling in proof:  # auto
        print(side + ": " + sibling)  # auto

    candidate = input("Text to check (Enter = saved record): ")  # auto
    if candidate == "":  # auto
        candidate = records[number]  # auto

    root = block["header"]["merkle_root"]  # auto
    if verify_proof(candidate, proof, root):  # auto
        print("Merkle proof valid")  # auto
    else:  # auto
        print("Merkle proof invalid")  # auto


def auto_main(miner):  # auto
    while True:  # auto
        chain = load_chain(CHAIN_PATH, miner, GENESIS_MESSAGE)  # auto
        show_menu(miner, chain)  # auto

        command = input("Choose: ").strip()  # auto

        if command == "0":  # auto
            return  # auto
        elif command == "1":  # auto
            add_record(miner)  # auto
        elif command == "2":  # auto
            show_pending(miner)  # auto
        elif command == "3":  # auto
            mine(miner)  # auto
        elif command == "4":  # auto
            verify(miner)  # auto
        elif command == "5":  # auto
            auto_show_blocks(miner)  # auto
        elif command == "6":  # auto
            auto_merkle_proof(miner)  # auto
        else:  # auto
            print("Unknown command")  # auto


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].strip() == "":
        raise SystemExit("Usage: python3 client.py MINER")

    auto_main(sys.argv[1].strip())
