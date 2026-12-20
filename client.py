
import json

from merkle import merkle_proof, verify_proof
import sys
from pathlib import Path

from blockchain import load_chain, mine_block, save_chain, verify_chain


CHAIN_PATH = Path(__file__).with_name("chain.json")
AUTHOR = "Akytuly Ardak"
GENESIS_MESSAGE = "assisted by Codex" 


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
def auto_select_block(blocks):  
    text = input("Block number: ")  

    try:  
        number = int(text)  
    except ValueError:  
        print("Enter a block number.")  
        return None  

    if number < 0 or number >= len(blocks):  
        print("Block not found.")  
        return None  

    return blocks[number]  


def auto_show_blocks(miner):  
    chain = load_chain(CHAIN_PATH, miner, GENESIS_MESSAGE)  
    blocks = chain["blocks"]  

    for block in blocks:  
        header = block["header"]  
        print("Block " + str(header["index"]) + " | Miner: " + header["miner"] + " | Records: " + str(len(block["records"])))  

    block = auto_select_block(blocks)  
    if block is not None:  
        print(json.dumps(block, ensure_ascii=False, indent=2))  


def auto_merkle_proof(miner):  
    chain = load_chain(CHAIN_PATH, miner, GENESIS_MESSAGE)  
    blocks = chain["blocks"]  

    block = auto_select_block(blocks)  
    if block is None:  
        return  

    records = block["records"]  
    for i in range(len(records)):  
        print(str(i) + ". " + records[i])  

    text = input("Record number: ")  
    try:  
        number = int(text)  
    except ValueError:  
        print("Enter a record number.")  
        return  

    if number < 0 or number >= len(records):  
        print("Record not found.")  
        return  

    proof = merkle_proof(records, number)  
    for side, sibling in proof:  
        print(side + ": " + sibling)  

    candidate = input("Text to check (Enter = saved record): ")  
    if candidate == "":  
        candidate = records[number]  

    root = block["header"]["merkle_root"]  
    if verify_proof(candidate, proof, root):  
        print("Merkle proof valid")  
    else:  
        print("Merkle proof invalid")  


def auto_main(miner):  
    while True:  
        chain = load_chain(CHAIN_PATH, miner, GENESIS_MESSAGE)  
        show_menu(miner, chain)  

        command = input("Choose: ").strip()  

        if command == "0":  
            return  
        elif command == "1":  
            add_record(miner)  
        elif command == "2":  
            show_pending(miner)  
        elif command == "3":  
            mine(miner)  
        elif command == "4":  
            verify(miner)  
        elif command == "5":  
            auto_show_blocks(miner)  
        elif command == "6":  
            auto_merkle_proof(miner)  
        else:  
            print("Unknown command")  


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].strip() == "":
        raise SystemExit("Usage: python3 client.py MINER")

    auto_main(sys.argv[1].strip())
