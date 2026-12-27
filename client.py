import json

from merkle import merkle_proof, verify_proof
import sys
from pathlib import Path

from blockchain import load_chain, mine_block, save_chain, verify_chain
import pos_chain  
from transactions import build_utxo, create_stake, create_transfer, create_unstake  
from wallet import load_wallet  

CHAIN_PATH = Path(__file__).with_name("chain-pos.json")  
WALLET_PATH = Path(__file__).with_name("wallet.json")  
AUTHOR = "Akytuly Ardak"
GENESIS_MESSAGE = "assisted by Codex" 


# AI-assisted (virtual assistant)
def show_menu(miner, chain):  
    print(f"=== My Blockchain === author: {AUTHOR} | Proof of Stake")  
    print(f"Client: {miner} | File: {CHAIN_PATH.name} | Blocks: {len(chain['blocks'])}")  
    print("1. Create account")  
    print("2. Accounts")  
    print("3. Send")  
    print("4. Stake")  
    print("5. Unstake")  
    print("6. Create block")  
    print("7. Verify")  
    print("8. Show blocks")  
    print("9. Find transaction")  
    print("10. Account history")  
    print("0. Exit")  
    print("View: virtual assistant")  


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


# AI-assisted (virtual assistant)
def show_blocks():  
    blocks = pos_chain.load_chain(CHAIN_PATH)["blocks"]  
    for block in blocks:  
        print(f"Block {block['number']} | Transactions: {len(block['transactions'])}")  

    selected = auto_select_block(blocks)  
    if selected is not None:  
        address = selected["validator"]  
        if address is not None:  
            names = {account["address"]: name for name, account in load_wallet(WALLET_PATH).items()}  
            print(f"Validator: {names.get(address, address)}")  
        print(json.dumps(selected, ensure_ascii=False, indent=2))  
    print("View: virtual assistant")  


# AI-assisted (virtual assistant)
def find_transaction():  
    tx_id = input("Transaction ID: ").strip().lower()  
    chain = pos_chain.load_chain(CHAIN_PATH)  
    sources = [(None, chain["pending"])]  
    sources.extend((block["number"], block["transactions"]) for block in chain["blocks"])  

    for number, transactions in sources:  
        for tx in transactions:  
            if tx["id"] != tx_id:  
                continue  
            if number is None:  
                print("Status: waiting")  
            else:  
                print("Status: confirmed")  
                print(f"Block: {number}")  
            print(json.dumps(tx, ensure_ascii=False, indent=2))  
            print("View: virtual assistant")  
            return  

    print("Transaction not found.")  
    print("View: virtual assistant")  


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


# AI-assisted (virtual assistant)
def create_account():  
    name = input("Account name: ").strip()  
    if not name:  
        print("Enter an account name.")  
    else:  
        try:  
            pos_chain.register_account(name, CHAIN_PATH, WALLET_PATH)  
        except ValueError as error:  
            print(f"Account rejected: {error}")  
        else:  
            print(f"Account {name} created. Faucet of 100 queued.")  
    print("View: virtual assistant")  


# AI-assisted (virtual assistant)
def show_accounts():  
    wallet = load_wallet(WALLET_PATH)  
    chain = pos_chain.load_chain(CHAIN_PATH)  
    utxo = build_utxo(chain["blocks"])  

    for name, account in wallet.items():  
        available = 0  
        locked = 0  

        for output in utxo.values():  
            if output["address"] != account["address"]:  
                continue  
            if output.get("locked", False):  
                locked += output["amount"]  
            else:  
                available += output["amount"]  

        print(f"{name} | Available: {available} | Locked: {locked}")  

    print("View: virtual assistant")  


# AI-assisted (virtual assistant)
def show_account_history():  
    name = input("Account name: ")
    wallet = load_wallet(WALLET_PATH)  
    if name not in wallet:
        print("Account not found")
        print("View: virtual assistant")  
        return
    address = wallet[name]["address"]

    outputs = {}

    for block in pos_chain.load_chain(CHAIN_PATH)["blocks"]:  
        for tx in block["transactions"]:
            received = 0
            spent = 0
            involved = False

            for item in tx["inputs"]:
                previous = outputs[(item["tx_id"], item["output_index"])]
                if previous["address"] == address:
                    spent += previous["amount"]
                    involved = True

            for output_index, output in enumerate(tx["outputs"]):
                outputs[(tx["id"], output_index)] = output
                if output["address"] == address:
                    received += output["amount"]
                    involved = True

            if involved:
                change = received - spent
                print(f"Block {block['number']} | {tx['type']} {change:+}")

    print("View: virtual assistant")


# AI-assisted (virtual assistant)
def send():  
    try:  
        wallet = load_wallet(WALLET_PATH)  
        sender_name = input("Sender account: ").strip()  
        if sender_name not in wallet:  
            raise ValueError("Sender account not found")  
        sender = wallet[sender_name]  

        recipient = input("Receiver name or address: ").strip()  
        if recipient in wallet:  
            receiver_address = wallet[recipient]["address"]  
        else:  
            exponent, separator, modulus = recipient.partition(":")  
            if not separator or not exponent.isdecimal() or not modulus.isdecimal():  
                raise ValueError("Enter a receiver name or a full e:n address")  
            e, n = int(exponent), int(modulus)  
            if e <= 0 or n <= 1:  
                raise ValueError("Invalid receiver address")  
            receiver_address = f"{e}:{n}"  

        amount = int(input("Amount: "))  
        blocks = pos_chain.load_chain(CHAIN_PATH)["blocks"]  
        tx = create_transfer(sender["address"], receiver_address, amount, blocks, sender["private_key"])  
        pos_chain.add_pending(tx, CHAIN_PATH)  
    except ValueError as error:  
        print(f"Transfer rejected: {error}")  
    else:  
        print(f"Transfer queued. Transaction ID: {tx['id']}")  
    print("View: virtual assistant")  


# AI-assisted (virtual assistant)
def manage_stake(unlock):  
    action = "Unstake" if unlock else "Stake"  
    try:  
        name = input("Account name: ").strip()  
        account = load_wallet(WALLET_PATH).get(name)  
        if account is None:  
            raise ValueError("Account not found")  
        address = account["address"]  
        private_key = account["private_key"]  
        blocks = pos_chain.load_chain(CHAIN_PATH)["blocks"]  

        if unlock:  
            locked_outputs = [  
                (key, output["amount"])  
                for key, output in build_utxo(blocks).items()  
                if output["address"] == address and output.get("locked", False)  
            ]  
            if not locked_outputs:  
                raise ValueError("This account has no locked outputs")  
            for number, (_, locked_amount) in enumerate(locked_outputs, start=1):  
                print(f"{number}. {locked_amount} locked coins")  
            choice = int(input("Locked output number: "))  
            if not 1 <= choice <= len(locked_outputs):  
                raise ValueError("Locked output not found")  
            (tx_id, output_index), amount = locked_outputs[choice - 1]  
            tx = create_unstake(address, tx_id, output_index, blocks, private_key)  
        else:  
            amount = int(input("Amount to lock: "))  
            tx = create_stake(address, amount, blocks, private_key)  

        pos_chain.add_pending(tx, CHAIN_PATH)  
    except ValueError as error:  
        print(f"{action} rejected: {error}")  
    else:  
        print(f"{action} queued: {amount} coins for {name}.")  
    print("View: virtual assistant")  


# AI-assisted (virtual assistant)
def create_block():  
    try:  
        block = pos_chain.create_block(CHAIN_PATH, WALLET_PATH)  
    except ValueError as error:  
        if str(error) == "Validator key not found":  
            blocks = pos_chain.load_chain(CHAIN_PATH)["blocks"]  
            stakes = pos_chain.get_stakes(blocks)  
            validator = pos_chain.choose_validator(stakes, blocks[-1]["hash"], len(blocks))  
            print(f"Validator's turn: {validator}. This wallet has no key for that validator.")  
        else:  
            print(f"Block rejected: {error}")  
    else:  
        validator = block["validator"]  
        for name, account in load_wallet(WALLET_PATH).items():  
            if account["address"] == validator:  
                validator = name  
                break  
        print(f"Block {block['number']} created by {validator}. Transactions: {len(block['transactions'])}")  
    print("View: virtual assistant")  


# AI-assisted (virtual assistant)
def verify_pos():  
    chain = pos_chain.load_chain(CHAIN_PATH)  
    print(pos_chain.verify_chain(chain))  
    print("View: virtual assistant")  


def auto_main(miner):  
    while True:  
        chain = pos_chain.init_chain(CHAIN_PATH, WALLET_PATH)  
        show_menu(miner, chain)  

        command = input("Choose: ").strip()  

        if command == "0":  
            return  
        elif command == "1":  
            create_account()  
        elif command == "2":  
            show_accounts()  
        elif command == "3":  
            send()  
        elif command == "4":  
            manage_stake(unlock=False)  
        elif command == "5":  
            manage_stake(unlock=True)  
        elif command == "6":  
            create_block()  
        elif command == "7":  
            verify_pos()  
        elif command == "8":  
            show_blocks()  
        elif command == "9":  
            find_transaction()  
        elif command == "10":  
            show_account_history()  
        else:  
            print("Unknown command")  


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].strip() == "":
        raise SystemExit("Usage: python3 client.py MINER")

    auto_main(sys.argv[1].strip())
