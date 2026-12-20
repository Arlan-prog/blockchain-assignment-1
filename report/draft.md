# Assignment 1 Task Explanations

I assembled and tested the project and revised this reference draft. Codex selected the excerpts and drafted the initial explanations. [PROMPTS.md](../PROMPTS.md) records the assistance.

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

**Written by.** I wrote this padding variant.

**Use of tools.** I asked how to pad the message. Codex explained the marker byte and the length field and supplied a reference example.

**Explanation.** My padding function appends 0x80 and adds zeros until the final 64-byte block has eight bytes left. It uses those bytes to store the original length in bits, with the most significant byte first. With 56 bytes of input, the marker and length field require another block. I checked the digest for abc and measured 122 changed output bits after changing the input to abd.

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

**Written by.** I integrated the proof verifier supplied by Codex.

**Use of tools.** Codex supplied a verification example. I also asked Claude for guidance on using Merkle proofs.

**Explanation.** When I verify a record, the function hashes its text and works through the sibling hashes in the proof. Each left or right label tells it how to order the two hashes before hashing the pair. The function compares the final result with the block's stored Merkle root. I checked that the original record passed and a changed record failed with the same proof.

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

**Written by.** I integrated and tested the storage code supplied by Codex.

**Use of tools.** I asked how to share the chain file. Codex supplied examples for reading and writing JSON and creating the first block.

**Explanation.** I ran two clients against the same chain.json file. If the file is missing, the loader creates a genesis block and an empty pending list, then saves them together. If the file exists, the loader reads the saved blocks and pending records. Reloading the file lets Miner2 see a block Miner1 just saved.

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

**Written by.** I wrote this nonce loop using a local counter.

**Use of tools.** I asked for a nonce-search example. Codex showed how to check the saved nonce against the resulting hash.

**Explanation.** My loop starts the nonce at zero and writes each candidate to the header before hashing it. If the hash starts with 00, the loop returns it and leaves the successful nonce in the header. Otherwise, the loop increments the nonce and tries again. When I mined block 1 with Miner1, it showed nonce 235 and a hash beginning with 00.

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

**Written by.** I integrated the chain checks using a Codex example and consulted other online examples.

**Use of tools.** I asked how to verify the chain. Codex supplied example checks and helped test an altered record.

**Explanation.** When I choose Verify, the program checks block numbers and previous hashes in order. It recalculates each block's Merkle root and header hash and checks the mining target after the genesis block. The verifier stops at the first failed check and reports its block number. After I changed a record in block 1, it reported a Merkle root mismatch.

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

**Written by.** I adapted the menu and connected the commands using Codex examples.

**Use of tools.** I asked where to connect the menu options. Codex supplied example calls for the block details and Merkle proof handlers.

**Explanation.** I used the menu to add records, mine a block, inspect its contents, and verify the chain. The loop reads the chain, displays the menu, and calls the handler for the number I enter. Commands that need the latest data read the shared file again. In the demo, I mined a block in Miner1 and verified it from Miner2.
