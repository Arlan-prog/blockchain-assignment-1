# Assignment 1 Task Explanations

Codex prepared this reference draft from the published project code and the recorded demonstration. The excerpts reflect the source at commit `92c9926`. The notes below identify the assistance used in each task.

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

**Code excerpt.** `merkle.py`, lines 56–69.

```python
def verify_proof(record, proof, expected_root):
    current = sha256(record.encode("utf-8"))

    for side, sibling in proof:
        if side == "left":
            pair = sibling + current
        elif side == "right":
            pair = current + sibling
        else:
            return False

        current = sha256(pair.encode("ascii"))

    return current == expected_root
```

**Written by.** Codex supplied this proof verifier and the student integrated it into the Merkle module.

**Use of tools.** The student asked how to implement and test a proof. Codex provided verifier examples and helped check a saved record and an altered record.

**Explanation.** The verifier hashes the selected record, then works through its sibling hashes one at a time. The left or right label tells it which hash goes first before it hashes the pair. The last comparison is with the root saved in the block header. If the submitted record changes, the same proof fails the comparison.

## 3. Blocks and Shared Storage

**Code excerpt.** `blockchain.py`, lines 39–51.

```python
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
```

**Written by.** Codex supplied this storage implementation and the student integrated and tested it.

**Use of tools.** The student asked for an example of shared file storage. Codex supplied examples of loading and saving JSON and creating the first block.

**Explanation.** Both clients read their chain from the same JSON file. On the first run, the loader creates a genesis block and an empty pending list, then saves them. On later runs, it reads the existing data. Reloading the file when a command runs lets one terminal see what the other terminal saved.

## 4. Mining with Proof of Work

**Code excerpt.** `blockchain.py`, lines 53–63.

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

**Code excerpt.** `blockchain.py`, lines 95–112.

```python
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
```

**Written by.** The student adapted the chain checks from an example supplied by Codex.

**Use of tools.** The student asked how to add chain verification. Codex gave an example and checked it against an intact chain and an altered record.

**Explanation.** The verifier checks block numbers and the links between consecutive blocks. It then recalculates the Merkle root from the records and the hash from the block header. It checks the two-zero mining rule for every block after the genesis block. It reports the first failed check and the number of the affected block.

## 6. Console Client

**Code excerpt.** `client.py`, lines 128–147.

```python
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
```

**Written by.** The student adapted the menu and connected the commands. Codex supplied the starter menu and examples for the handlers.

**Use of tools.** The student asked for a console menu and help placing the block-details and proof handlers. Codex supplied examples and tested the commands with two clients using a temporary chain.

**Explanation.** The menu reads the current chain and displays the available commands. The selected number determines whether the client adds a record, mines, verifies, shows block details, or checks a Merkle proof. The command handlers read the shared file when they need current data. That is how one client can verify a block mined in the other terminal.
