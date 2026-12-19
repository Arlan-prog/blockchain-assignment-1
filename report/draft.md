# Assignment 1 Task Explanations

Codex prepared this reference draft from the published project code and the recorded demonstration. The notes below identify the assistance used in each task.

## 1. Hash Function by Hand

**Code excerpt.** `sha256.py`, lines 25–42.

```python
def pad(data):
    # длина сообщения в битах
    bit_length = len(data) * 8

    # добавляем байт 0x80 (это бит "1" и семь нулей)
    padded = data + b"\x80"

    # добиваем нулями, пока длина не станет 56 по модулю 64
    zeros = (56 - len(padded)) % 64
    padded += b"\x00" * zeros

    # длину в битах раскладываем на 8 байт вручную, старший байт первым
    length_bytes = b""
    for i in range(7, -1, -1):
        length_bytes += bytes([(bit_length >> (i * 8)) & 0xFF])
    padded += length_bytes

    return padded
```

**Written by.** The student wrote this padding variant. Codex explained the layout and supplied a reference example.

**Use of tools.** The student asked how to handle padding and why 56 input bytes need another block. Codex explained the 0x80 marker, the length field, and the checks at 55 and 56 bytes.

**Explanation.** SHA-256 processes 64 bytes at a time, so this function prepares the input before hashing. It appends the marker byte, then adds zeros until eight bytes remain for the original length. The last eight bytes store that length in bits, with the most significant byte first. A 56-byte input needs two blocks because the marker and the eight-byte length will not fit in one.

## 2. Merkle Tree

**Code excerpt.** `merkle.py`, lines 57–70.

```python
def verify_proof_synthetic(record, proof, expected_root):  # synthetic
    current_synthetic = sha256(record.encode("utf-8"))  # synthetic

    for side_synthetic, sibling_synthetic in proof:  # synthetic
        if side_synthetic == "left":  # synthetic
            pair_synthetic = sibling_synthetic + current_synthetic  # synthetic
        elif side_synthetic == "right":  # synthetic
            pair_synthetic = current_synthetic + sibling_synthetic  # synthetic
        else:  # synthetic
            return False  # synthetic

        current_synthetic = sha256(pair_synthetic.encode("ascii"))  # synthetic

    return current_synthetic == expected_root  # synthetic
```

**Written by.** Codex supplied this proof verifier and the student integrated it into the Merkle module.

**Use of tools.** The student asked how to implement and test a proof. Codex provided verifier examples and helped check a saved record and an altered record.

**Explanation.** The verifier hashes the selected record, then works through its sibling hashes one at a time. The left or right label tells it which hash goes first before it hashes the pair. The last comparison is with the root saved in the block header. If the submitted record changes, the same proof fails the comparison.

## 3. Blocks and Shared Storage

**Code excerpt.** `blockchain.py`, lines 40–52.

```python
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
```

**Written by.** Codex supplied this storage implementation and the student integrated and tested it.

**Use of tools.** The student asked for an example of shared file storage. Codex supplied examples of loading and saving JSON and creating the first block.

**Explanation.** Both clients read their chain from the same JSON file. On the first run, the loader creates a genesis block and an empty pending list, then saves them. On later runs, it reads the existing data. Reloading the file when a command runs lets one terminal see what the other terminal saved.

## 4. Mining with Proof of Work

**Code excerpt.** `blockchain.py`, lines 54–64.

```python
def find_nonce(header):
    nonce = 0

    while True:
        header["nonce"] = nonce
        digest = hash_header(header)

        if digest[:2] == "00":
            return digest

        nonce += 1
```

**Written by.** The student wrote the local-counter variant after reviewing a Codex example.

**Use of tools.** The student asked for a nonce-search example. Codex explained the search loop and helped confirm that the saved nonce reproduces the returned hash.

**Explanation.** Mining starts with a nonce of zero. The function writes each trial nonce to the header and hashes that header. It stops when the digest starts with two hexadecimal zeros. The block keeps the successful nonce and its matching hash for later verification.

## 5. Chain Verification

**Code excerpt.** `blockchain.py`, lines 96–113.

```python
        if header_neural["index"] != i_neural:  # neural
            return "Block " + str(i_neural) + ": wrong block number (neural)"  # neural

        if header_neural["previous_hash"] != prev_hash_neural:  # neural
            return "Block " + str(i_neural) + ": wrong previous hash (neural)"  # neural

        records_neural = block_neural["records"]  # neural
        if len(records_neural) == 0 or merkle_root(records_neural) != header_neural["merkle_root"]:  # neural
            return "Block " + str(i_neural) + ": wrong Merkle root (neural)"  # neural

        digest_neural = hash_header(header_neural)  # neural
        if block_neural["hash"] != digest_neural:  # neural
            return "Block " + str(i_neural) + ": wrong block hash (neural)"  # neural

        if i_neural > 0 and digest_neural[:2] != "00":  # neural
            return "Block " + str(i_neural) + ": wrong proof of work (neural)"  # neural

        prev_hash_neural = digest_neural  # neural
```

**Written by.** The student adapted the chain checks from an example supplied by Codex.

**Use of tools.** The student asked how to add chain verification. Codex gave an example and checked it against an intact chain and an altered record.

**Explanation.** The verifier checks block numbers and the links between consecutive blocks. It then recalculates the Merkle root from the records and the hash from the block header. It checks the two-zero mining rule for every block after the genesis block. It reports the first failed check and the number of the affected block.

## 6. Console Client

**Code excerpt.** `client.py`, lines 129–148.

```python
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
```

**Written by.** The student adapted the menu and connected the commands. Codex supplied the starter menu and examples for the handlers.

**Use of tools.** The student asked for a console menu and help placing the block-details and proof handlers. Codex supplied examples and tested the commands with two clients using a temporary chain.

**Explanation.** The menu reads the current chain and displays the available commands. The selected number determines whether the client adds a record, mines, verifies, shows block details, or checks a Merkle proof. The command handlers read the shared file when they need current data. That is how one client can verify a block mined in the other terminal.
