
import unittest 
from pathlib import Path 
from tempfile import TemporaryDirectory  
from unittest.mock import patch

import pos_chain  # [AI]
from rsa import decrypt, encrypt, generate_keys  
from signature import sign, verify  
from transactions import ( 
    build_utxo,  # ардак
    create_faucet,  
    create_stake,  # 
    create_transfer,  # 
    create_unstake,  # 
    get_balance,  # 
    validate_transfer,  # 
)  # [AI]


class RSASignatureTests_generated(unittest.TestCase):  # 
    @classmethod  
    def setUpClass(cls):  # 
        cls.public_key_artificial, cls.private_key_artificial = generate_keys()  
        cls.other_public_key_artificial, cls.other_private_key_artificial = generate_keys()  # [AI]

    def test_rsa_assignment_example_artificial(self):  # [AI]
        encrypted_artificial = encrypt("A", (17, 3233))  # [AI]
        self.assertEqual(encrypted_artificial, [(2790, 1)])  # [AI]
        self.assertEqual(decrypt(encrypted_artificial, (2753, 3233)), "A")  # [AI]

    def test_generated_keys_have_distinct_moduli_artificial(self):  # [AI]
        modulus_artificial = self.public_key_artificial[1]  # [AI]
        self.assertGreaterEqual(modulus_artificial.bit_length(), 512)  # [AI]
        self.assertEqual(modulus_artificial, self.private_key_artificial[1])  # [AI]
        self.assertNotEqual(modulus_artificial, self.other_public_key_artificial[1])  # [AI]

    def test_rsa_round_trip_preserves_utf8_across_chunks_artificial(self):  # [AI]
        block_size_artificial = (self.public_key_artificial[1].bit_length() - 1) // 8  # [AI]
        message_artificial = "\x00" + "A" * (block_size_artificial - 2) + "Қазақша мәтін"  # [AI]
        encrypted_artificial = encrypt(message_artificial, self.public_key_artificial)  # [AI]
        self.assertGreater(len(encrypted_artificial), 1)  # [AI]
        self.assertEqual(decrypt(encrypted_artificial, self.private_key_artificial), message_artificial)  # [AI]
        self.assertEqual(decrypt(encrypt("", self.public_key_artificial), self.private_key_artificial), "")  # [AI]

    def test_rsa_wrong_private_key_does_not_recover_message_artificial(self):  # [AI]
        message_artificial = "Сәлем, әлем!"  # [AI]
        encrypted_artificial = encrypt(message_artificial, self.public_key_artificial)  # [AI]
        try:  # [AI]
            decoded_artificial = decrypt(encrypted_artificial, self.other_private_key_artificial)  # [AI]
        except (OverflowError, ValueError):  # [AI]
            return  # [AI]
        self.assertNotEqual(decoded_artificial, message_artificial)  # [AI]

    def test_signature_accepts_original_message_artificial(self):  # [AI]
        message_artificial = "Alice -> Bob: 30"  # [AI]
        signature_artificial = sign(message_artificial, self.private_key_artificial)  # [AI]
        self.assertTrue(verify(message_artificial, signature_artificial, self.public_key_artificial))  # [AI]

    def test_signature_rejects_changed_message_artificial(self):  # [AI]
        signature_artificial = sign("Alice -> Bob: 30", self.private_key_artificial)  # [AI]
        self.assertFalse(verify("Alice -> Bob: 31", signature_artificial, self.public_key_artificial))  # [AI]

    def test_signature_rejects_wrong_public_key_artificial(self):  # [AI]
        message_artificial = "Alice -> Bob: 30"  # [AI]
        signature_artificial = sign(message_artificial, self.private_key_artificial)  # [AI]
        self.assertFalse(verify(message_artificial, signature_artificial, self.other_public_key_artificial))  # [AI]


class TransactionTests_generated(unittest.TestCase):  # [AI]
    @classmethod  # [AI]
    def setUpClass(cls):  # [AI]
        alice_public_artificial, cls.alice_private_artificial = generate_keys()  # [AI]
        bob_public_artificial, _ = generate_keys()  # [AI]
        cls.alice_artificial = f"{alice_public_artificial[0]}:{alice_public_artificial[1]}"  # [AI]
        cls.bob_artificial = f"{bob_public_artificial[0]}:{bob_public_artificial[1]}"  # [AI]

    def setUp(self):  # [AI]
        self.faucet_artificial = create_faucet(self.alice_artificial)  # [AI]
        self.blocks_artificial = [{"transactions": [self.faucet_artificial]}]  # [AI]

    def make_transfer_artificial(self, amount_artificial):  # [AI]
        return create_transfer(  # [AI]
            self.alice_artificial, self.bob_artificial, amount_artificial,  # [AI]
            self.blocks_artificial, self.alice_private_artificial,  # [AI]
        )  # [AI]

    def test_transfer_spends_utxo_and_returns_change_artificial(self):  # [AI]
        transfer_artificial = self.make_transfer_artificial(30)  # [AI]
        self.assertTrue(validate_transfer(transfer_artificial, self.blocks_artificial, []))  # [AI]
        self.assertEqual(transfer_artificial["outputs"], [  # [AI]
            {"address": self.bob_artificial, "amount": 30},  # [AI]
            {"address": self.alice_artificial, "amount": 70},  # [AI]
        ])  # [AI]

        confirmed_artificial = self.blocks_artificial + [{"transactions": [transfer_artificial]}]  # [AI]
        self.assertNotIn((self.faucet_artificial["id"], 0), build_utxo(confirmed_artificial))  # [AI]
        self.assertEqual(get_balance(self.alice_artificial, confirmed_artificial), 70)  # [AI]
        self.assertEqual(get_balance(self.bob_artificial, confirmed_artificial), 30)  # [AI]

    def test_transfer_rejects_insufficient_funds_artificial(self):  # [AI]
        with self.assertRaisesRegex(ValueError, "Insufficient funds"):  # [AI]
            self.make_transfer_artificial(500)  # [AI]

    def test_transfer_rejects_pending_and_spent_inputs_artificial(self):  # [AI]
        first_artificial = self.make_transfer_artificial(30)  # [AI]
        second_artificial = self.make_transfer_artificial(20)  # [AI]
        with self.assertRaisesRegex(ValueError, "Input already pending"):  # [AI]
            validate_transfer(second_artificial, self.blocks_artificial, [first_artificial])  # [AI]

        confirmed_artificial = self.blocks_artificial + [{"transactions": [first_artificial]}]  # [AI]
        with self.assertRaisesRegex(ValueError, "Input not found or already spent"):  # [AI]
            validate_transfer(second_artificial, confirmed_artificial, [])  # [AI]


class ProofOfStakeTests_generated(unittest.TestCase):  # [AI]
    def setUp(self):  # [AI]
        folder_artificial = TemporaryDirectory()  # [AI]
        self.addCleanup(folder_artificial.cleanup)  # [AI]
        self.chain_path_artificial = Path(folder_artificial.name) / "chain-pos.json"  # [AI]
        self.wallet_path_artificial = Path(folder_artificial.name) / "wallet.json"  # [AI]
        chain_artificial = pos_chain.init_chain(self.chain_path_artificial, self.wallet_path_artificial)  # [AI]
        self.genesis_artificial = chain_artificial["blocks"][0]  # [AI]
        self.genesis_tx_artificial = self.genesis_artificial["transactions"][0]  # [AI]
        self.validator_artificial = self.genesis_tx_artificial["outputs"][0]["address"]  # [AI]

    def test_genesis_is_unsigned_and_locks_initial_stake_artificial(self):  # [AI]
        self.assertEqual(self.genesis_artificial["number"], 0)  # [AI]
        self.assertIsNone(self.genesis_artificial["validator"])  # [AI]
        self.assertIsNone(self.genesis_artificial["signature"])  # [AI]
        self.assertEqual(self.genesis_tx_artificial["type"], "genesis")  # [AI]
        self.assertEqual(pos_chain.get_stakes([self.genesis_artificial]), {self.validator_artificial: 50})  # [AI]

    def test_validator_selection_respects_weight_boundaries_artificial(self):  # [AI]
        stakes_artificial = {"Carol": 20, "Bob": 30, "Alice": 50}  # [AI]
        cases_artificial = ((0, "Alice"), (49, "Alice"), (50, "Bob"), (79, "Bob"), (80, "Carol"), (99, "Carol"))  # [AI]
        for ticket_artificial, expected_artificial in cases_artificial:  # [AI]
            with self.subTest(ticket=ticket_artificial):  # [AI]
                with patch.object(pos_chain, "sha256", return_value=f"{ticket_artificial:064x}"):  # [AI]
                    self.assertEqual(  # [AI]
                        pos_chain.choose_validator(stakes_artificial, self.genesis_artificial["hash"], 1),  # [AI]
                        expected_artificial,  # [AI]
                    )  # [AI]

    def test_validator_creates_signed_block_with_reward_artificial(self):  # [AI]
        bob_artificial = pos_chain.register_account("Bob", self.chain_path_artificial, self.wallet_path_artificial)  # [AI]
        block_artificial = pos_chain.create_block(self.chain_path_artificial, self.wallet_path_artificial)  # [AI]
        self.assertEqual(block_artificial["validator"], self.validator_artificial)  # [AI]
        self.assertEqual(block_artificial["previous_hash"], self.genesis_artificial["hash"])  # [AI]
        rewards_artificial = [tx_artificial for tx_artificial in block_artificial["transactions"]  # [AI]
                              if tx_artificial["type"] == "reward"]  # [AI]
        self.assertEqual(len(rewards_artificial), 1)  # [AI]
        self.assertEqual(rewards_artificial[0]["outputs"], [{"address": self.validator_artificial, "amount": 10}])  # [AI]

        chain_artificial = pos_chain.load_chain(self.chain_path_artificial)  # [AI]
        self.assertEqual(chain_artificial["pending"], [])  # [AI]
        self.assertEqual(get_balance(bob_artificial, chain_artificial["blocks"]), 100)  # [AI]
        self.assertEqual(pos_chain.verify_chain(chain_artificial), "Blockchain is valid")  # [AI]

    def test_stake_applies_after_its_block_and_unstake_unlocks_coins_artificial(self):  # [AI]
        bob_artificial = pos_chain.register_account("Bob", self.chain_path_artificial, self.wallet_path_artificial)  # [AI]
        pos_chain.create_block(self.chain_path_artificial, self.wallet_path_artificial)  # [AI]
        blocks_artificial = pos_chain.load_chain(self.chain_path_artificial)["blocks"]  # [AI]
        key_artificial = pos_chain.find_private_key(bob_artificial, self.wallet_path_artificial)  # [AI]
        stake_artificial = create_stake(bob_artificial, 50, blocks_artificial, key_artificial)  # [AI]
        pos_chain.add_pending(stake_artificial, self.chain_path_artificial)  # [AI]

        block_artificial = pos_chain.create_block(self.chain_path_artificial, self.wallet_path_artificial)  # [AI]
        self.assertEqual(block_artificial["validator"], self.validator_artificial)  # [AI]
        blocks_artificial = pos_chain.load_chain(self.chain_path_artificial)["blocks"]  # [AI]
        self.assertEqual(pos_chain.get_stakes(blocks_artificial), {self.validator_artificial: 50, bob_artificial: 50})  # [AI]

        unstake_artificial = create_unstake(bob_artificial, stake_artificial["id"], 0, blocks_artificial, key_artificial)  # [AI]
        pos_chain.add_pending(unstake_artificial, self.chain_path_artificial)  # [AI]
        pos_chain.create_block(self.chain_path_artificial, self.wallet_path_artificial)  # [AI]
        chain_artificial = pos_chain.load_chain(self.chain_path_artificial)  # [AI]
        self.assertEqual(pos_chain.get_stakes(chain_artificial["blocks"]), {self.validator_artificial: 50})  # [AI]
        released_artificial = build_utxo(chain_artificial["blocks"])[(unstake_artificial["id"], 0)]  # [AI]
        self.assertEqual(released_artificial["amount"], 50)  # [AI]
        self.assertFalse(released_artificial.get("locked", False))  # [AI]
        self.assertEqual(pos_chain.verify_chain(chain_artificial), "Blockchain is valid")  # [AI]

    def test_cannot_unstake_last_validator_artificial(self):  # [AI]
        key_artificial = pos_chain.find_private_key(self.validator_artificial, self.wallet_path_artificial)  # [AI]
        unstake_artificial = create_unstake(  # [AI]
            self.validator_artificial, self.genesis_tx_artificial["id"], 0, [self.genesis_artificial], key_artificial,  # [AI]
        )  # [AI]
        with self.assertRaisesRegex(ValueError, "Cannot unstake the last stake"):  # [AI]
            pos_chain.add_pending(unstake_artificial, self.chain_path_artificial)  # [AI]

    def test_verifier_rejects_changed_reward_amount_artificial(self):  # [AI]
        pos_chain.create_block(self.chain_path_artificial, self.wallet_path_artificial)  # [AI]
        chain_artificial = pos_chain.load_chain(self.chain_path_artificial)  # [AI]
        self.assertEqual(pos_chain.verify_chain(chain_artificial), "Blockchain is valid")  # [AI]
        chain_artificial["blocks"][1]["transactions"][0]["outputs"][0]["amount"] = 11  # [AI]
        self.assertEqual(pos_chain.verify_chain(chain_artificial), "Block 1: Invalid transaction id")  # [AI]
