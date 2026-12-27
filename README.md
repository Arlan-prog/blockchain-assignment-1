# Assignment 2 — Accounts, Signed Transactions, and Proof of Stake

AITU Blockchain Technologies 1. This Python console project uses student-implemented RSA with a modulus of at least 512 bits, RSA signatures, and a ledger of unspent transaction outputs (UTXO). It reuses the SHA-256 and Merkle tree modules from Assignment 1. The Proof of Stake rule selects who can create the next block based on the coins locked before that block.

## Run the program

Use Python 3. The project requires no third-party packages. From the repository root, open two terminal windows in the same directory. Run one client in each window.

```bash
python3 -B client.py Miner1
```

```bash
python3 -B client.py Miner2
```

`Miner1` and `Miner2` are client labels. Both clients read `chain-pos.json` next to `client.py`. On the first run, the program creates a genesis block that locks 50 coins for the account named `Validator`. It stores private keys separately in `wallet.json`. The chain and wallet files are local and ignored by Git.

| Menu | Action |
| --- | --- |
| `1` | Create an account and queue its 100-coin faucet transaction. |
| `2` | Show available and locked balances for wallet accounts. |
| `3` | Sign and queue a transfer. Enter the sender's wallet name, the receiver's name or full `e:n` address, and an amount. |
| `4` | Queue a stake transaction to lock coins. |
| `5` | Select a locked output and queue an unstake transaction. |
| `6` | Create a block if the wallet has the selected validator's key. |
| `7` | Verify the chain and report the first invalid block. |
| `8` | List the blocks and show the selected block's details. |
| `9` | Find a transaction by full ID and show its waiting or confirmed status. |
| `10` | Show an account's confirmed transaction history. |
| `0` | Exit the client. |

### Two-client demo

Start with a fresh chain and wallet in a separate copy of the Python files if you want the block numbers below to match.

1. In Miner1, use `1` to create `Alice` and `Bob`, then use `6` to create block 1. In Miner2, use `2` to see 100 available coins for each account.
2. In Miner1, use `3` to send 30 from `Alice` to `Bob`, then use `6` to create block 2. In Miner2, use `2` to see Alice with 70 and Bob with 130. Use `7` to check that the output is `Blockchain is valid`.
3. Use `8` to open block 2 and copy the transfer's `id`. Use `9` to look up that ID and confirm it is in block 2. Use `10` to see `transfer -30` in Alice's history and `transfer +30` in Bob's.
4. In Miner1, use `4` to lock 50 coins for `Bob`, then use `6` to confirm the stake. In Miner2, use `2` to see Bob with 80 available and 50 locked. Bob is eligible to create blocks from the next block onward.

## Run the tests

Run the full suite from the repository root.

```bash
python3 -B -m unittest discover -v
```

Run only the Assignment 2 tests with:

```bash
python3 -B -m unittest -v test_assignment2
```

`test_assignment2.py` covers RSA encryption and decryption, signature verification, transaction validation and change, validator selection, block rewards, staking, and rejection of invalid data. `test_blockchain.py` contains the Assignment 1 regression tests, including the SHA-256 and Merkle checks. The Proof of Stake tests use temporary chain and wallet files.

## Project files

- `rsa.py` and `signature.py` implement RSA operations and digital signatures.
- `wallet.py` manages local accounts and private keys.
- `transactions.py` builds and checks signed transactions and tracks unspent outputs.
- `pos_chain.py` manages the Proof of Stake chain, validator selection, block rewards, and verification.
- `client.py` runs the console and explorer. `sha256.py` and `merkle.py` supply the reused hash and Merkle functions. `blockchain.py` contains the Assignment 1 Proof of Work implementation used by its tests.

