# Contains Codex-derived code. See PROMPTS.md for the source attribution.
import unittest
from pathlib import Path  # [AI]
from tempfile import TemporaryDirectory  # [AI]

from blockchain import hash_header, load_chain, mine_block, save_chain, verify_chain  # [AI]
from merkle import merkle_proof, merkle_root, verify_proof
from sha256 import sha256


class BlockchainTests(unittest.TestCase):
    def test_sha256_abc(self):
        expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        self.assertEqual(sha256(b"abc"), expected)

    def test_merkle_proof(self):
        records = ["a", "b", "c"]
        root = merkle_root(records)
        proof = merkle_proof(records, 2)

        # настоящая запись проходит проверку
        self.assertTrue(verify_proof("c", proof, root))

        # подделанная запись не проходит
        self.assertFalse(verify_proof("x", proof, root))

    def test_sha256_empty(self):
        expected = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        self.assertEqual(sha256(b""), expected)

    def test_merkle_root_two_records(self):
        expected = "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da"
        self.assertEqual(merkle_root(["a", "b"]), expected)

    def test_merkle_root_three_records(self):
        expected = "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38"
        self.assertEqual(merkle_root(["a", "b", "c"]), expected)


    def test_mining_saves_reward_records_and_proof_of_work_artificial(self):  # [AI]
        with TemporaryDirectory() as folder_artificial:  # [AI]
            path_artificial = Path(folder_artificial) / "chain.json"  # [AI]
            transaction_artificial = "Alice -> Bob: 10"  # [AI]
            chain_artificial = load_chain(path_artificial, "Miner1", "Genesis")  # [AI]
            chain_artificial["pending"].append(transaction_artificial)  # [AI]
            save_chain(path_artificial, chain_artificial)  # [AI]
            block_artificial = mine_block(path_artificial, "Miner2", "Genesis")  # [AI]
            saved_artificial = load_chain(path_artificial, "Miner1", "Genesis")  # [AI]

            self.assertEqual(block_artificial["header"]["previous_hash"], chain_artificial["blocks"][0]["hash"])  # [AI]
            self.assertEqual(block_artificial["records"], ["reward -> Miner2: 50", transaction_artificial])  # [AI]
            self.assertTrue(block_artificial["hash"].startswith("00"))  # [AI]
            self.assertEqual(block_artificial["hash"], hash_header(block_artificial["header"]))  # [AI]
            self.assertEqual(saved_artificial["blocks"][-1], block_artificial)  # [AI]
            self.assertEqual(saved_artificial["pending"], [])  # [AI]

    def test_verify_chain_reports_the_first_changed_block_artificial(self):  # [AI]
        with TemporaryDirectory() as folder_artificial:  # [AI]
            path_artificial = Path(folder_artificial) / "chain.json"  # [AI]
            mine_block(path_artificial, "Miner1", "Genesis")  # [AI]
            chain_artificial = load_chain(path_artificial, "Miner2", "Genesis")  # [AI]

            self.assertEqual(verify_chain(chain_artificial), "Blockchain is valid")  # [AI]
            chain_artificial["blocks"][1]["records"][0] = "Changed record"  # [AI]
            save_chain(path_artificial, chain_artificial)  # [AI]
            saved_artificial = load_chain(path_artificial, "Miner2", "Genesis")  # [AI]
            self.assertEqual(verify_chain(saved_artificial), "Block 1: wrong Merkle root (neural)")  # [AI]


if __name__ == "__main__":
    unittest.main()
