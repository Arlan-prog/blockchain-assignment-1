import unittest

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


if __name__ == "__main__":
    unittest.main()
