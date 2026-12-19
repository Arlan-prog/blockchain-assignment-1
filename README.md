# Bitcoin-style Mining

AITU Blockchain Technologies 1, Assignment 1. This Python console project implements SHA-256, a Merkle tree, and a shared blockchain with a simple proof-of-work rule.

## Run the demo

Use Python 3. The project uses the standard library and requires no package installation. From the repository root, start a client in each of two terminal windows.

```bash
python3 -B client.py Miner1
```

```bash
python3 -B client.py Miner2
```

Both clients use `chain.json` next to `client.py`. If the file is missing, the first launch creates a genesis block with the record `Genesis`. Later launches resume the saved chain, including its genesis record and any pending records.

| Command | Action |
| --- | --- |
| `1` | Add a text record to the shared pending list. |
| `2` | Show pending records. |
| `3` | Mine a block, save it to the shared chain, and clear the pending list. The output shows the block number, record count, Merkle root, nonce, and block hash. |
| `4` | Verify the saved chain and report the first check that fails. |
| `5` | List blocks and show the selected block's header, records, and hash. |
| `6` | Select a block and record, show the sibling hashes, and verify the record against the Merkle root in the block header. |
| `0` | Exit the client. |

On a new chain, choose `1` in Miner1 for each of these three records.

```text
Alice -> Bob: 30
Bob -> Carol: 20
Carol -> Alice: 10
```

Choose `3` in Miner1 to mine block 1. It has the reward and the three records. Choose `4` in Miner2 to verify the same chain. In Miner2, add another record and mine block 2. Then verify the result and mine block 3 in Miner1.

To check a Merkle proof, choose `6`, select block `1` and record `1`, then press Enter to verify the saved record. Record `0` is the miner reward. To demonstrate tamper detection, back up `chain.json`, edit an old record in the file, then choose `4` in either client. Restore the backup after the demonstration.

## Tests

```bash
python3 -B -m unittest -v
```

The tests cover SHA-256 digest vectors, Merkle roots and proofs, mining and shared-state updates, and verification of an altered chain.

The avalanche example changes one character. Run this command to reproduce the 122 changed bits reported for `abc` and `abd`.

```bash
python3 -B -c 'from sha256 import sha256; print((int(sha256(b"abc"), 16) ^ int(sha256(b"abd"), 16)).bit_count())'
```

## Project structure

- `sha256.py` implements SHA-256 with the constants from [FIPS 180-4](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.180-4.pdf).
- `merkle.py` builds roots and generates and verifies proofs. Each parent hashes the concatenated hexadecimal text of its child hashes. At an odd-sized level, the final hash is paired with itself.
- `blockchain.py` stores the chain and the pending list in one JSON file. It hashes each block's header, including the Merkle root and previous block hash. Mining searches nonce values until a header hash starts with `00`.
- `client.py` connects the console commands to the shared chain.
- `test_blockchain.py` contains the automated checks.

## Limits and contribution

**This simplified project is for learning only. It has not been audited. Never use it for real data or money.** Records are plain text. The demo uses one shared local file, sequential writes from the clients, and a fixed two-digit hexadecimal mining target.

The student assembled and ran the project, implemented variants of the SHA-256 routines and nonce loop, and ran the SHA-256, Merkle, and mining checks. Codex supplied examples for SHA-256, the Merkle tree, chain storage, mining and verification, and the console client. The student reported writing the padding variant. The saved Merkle proof generation and verification code uses Codex examples, while the student integrated the Merkle module and ran its tests. The block header and JSON storage implementation also uses Codex examples.

Source files containing Codex-provided or Codex-derived lines include `merkle.py`, `blockchain.py`, `client.py`, and `test_blockchain.py`. Codex added the mining and altered-chain tests. [PROMPTS.md](PROMPTS.md) records the assistance by area, including the SHA-256 reference examples and report assistance.

The source at commit `1e47c0b` used `synthetic`, `suggested`, `neural`, and `auto` to mark identified Codex examples, and `[AI]` for the additional tests. At that revision, the genesis record was `assisted by Codex` and verification errors from the marked checks ended in `(neural)`. Commit `92c9926` removed those inline markers and error suffixes and set the genesis record to `Genesis`. The contributions are recorded above and in [PROMPTS.md](PROMPTS.md).
