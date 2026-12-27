
import unittest 
from pathlib import Path 
from tempfile import TemporaryDirectory  
from unittest.mock import patch

import pos_chain  
from rsa import decrypt, encrypt, generate_keys  
from signature import sign, verify  
from transactions import ( 
    build_utxo, 
    create_faucet,  
    create_stake, 
    create_transfer, 
    create_unstake, 
    get_balance, 
    validate_transfer, 
)  


class RSASignatureTests_generated(unittest.TestCase): 
    @classmethod  
    def setUpClass(cls): 
        cls.public_key_artificial, cls.private_key_artificial = generate_keys()  
        cls.other_public_key_artificial, cls.other_private_key_artificial = generate_keys()  

    def test_rsa_assignment_example_artificial(self):  
        encrypted_artificial = encrypt("A", (17, 3233))  
        self.assertEqual(encrypted_artificial, [(2790, 1)])  
        self.assertEqual(decrypt(encrypted_artificial, (2753, 3233)), "A")  

    def test_generated_keys_have_distinct_moduli_artificial(self):  
        modulus_artificial = self.public_key_artificial[1]  
        self.assertGreaterEqual(modulus_artificial.bit_length(), 512)  
        self.assertEqual(modulus_artificial, self.private_key_artificial[1])  
        self.assertNotEqual(modulus_artificial, self.other_public_key_artificial[1])  

    def test_rsa_round_trip_preserves_utf8_across_chunks_artificial(self):  
        block_size_artificial = (self.public_key_artificial[1].bit_length() - 1) // 8  
        message_artificial = "\x00" + "A" * (block_size_artificial - 2) + "Қазақша мәтін"  
        encrypted_artificial = encrypt(message_artificial, self.public_key_artificial)  
        self.assertGreater(len(encrypted_artificial), 1)  
        self.assertEqual(decrypt(encrypted_artificial, self.private_key_artificial), message_artificial)  
        self.assertEqual(decrypt(encrypt("", self.public_key_artificial), self.private_key_artificial), "")  

    def test_rsa_wrong_private_key_does_not_recover_message_artificial(self):  
        message_artificial = "Сәлем, әлем!"  
        encrypted_artificial = encrypt(message_artificial, self.public_key_artificial)  
        try:  
            decoded_artificial = decrypt(encrypted_artificial, self.other_private_key_artificial)  
        except (OverflowError, ValueError):  
            return  
        self.assertNotEqual(decoded_artificial, message_artificial)  

    def test_signature_accepts_original_message_artificial(self):  
        message_artificial = "Alice -> Bob: 30"  
        signature_artificial = sign(message_artificial, self.private_key_artificial)  
        self.assertTrue(verify(message_artificial, signature_artificial, self.public_key_artificial))  

    def test_signature_rejects_changed_message_artificial(self):  
        signature_artificial = sign("Alice -> Bob: 30", self.private_key_artificial)  
        self.assertFalse(verify("Alice -> Bob: 31", signature_artificial, self.public_key_artificial))  

    def test_signature_rejects_wrong_public_key_artificial(self):  
        message_artificial = "Alice -> Bob: 30"  
        signature_artificial = sign(message_artificial, self.private_key_artificial)  
        self.assertFalse(verify(message_artificial, signature_artificial, self.other_public_key_artificial))  


class TransactionTests_generated(unittest.TestCase):  
    @classmethod  
    def setUpClass(cls):  
        alice_public_artificial, cls.alice_private_artificial = generate_keys()  
        bob_public_artificial, _ = generate_keys()  
        cls.alice_artificial = f"{alice_public_artificial[0]}:{alice_public_artificial[1]}"  
        cls.bob_artificial = f"{bob_public_artificial[0]}:{bob_public_artificial[1]}"  

    def setUp(self):  
        self.faucet_artificial = create_faucet(self.alice_artificial)  
        self.blocks_artificial = [{"transactions": [self.faucet_artificial]}]  

    def make_transfer_artificial(self, amount_artificial):  
        return create_transfer(  
            self.alice_artificial, self.bob_artificial, amount_artificial,  
            self.blocks_artificial, self.alice_private_artificial,  
        )  

    def test_transfer_spends_utxo_and_returns_change_artificial(self):  
        transfer_artificial = self.make_transfer_artificial(30)  
        self.assertTrue(validate_transfer(transfer_artificial, self.blocks_artificial, []))  
        self.assertEqual(transfer_artificial["outputs"], [  
            {"address": self.bob_artificial, "amount": 30},  
            {"address": self.alice_artificial, "amount": 70},  
        ])  

        confirmed_artificial = self.blocks_artificial + [{"transactions": [transfer_artificial]}]  
        self.assertNotIn((self.faucet_artificial["id"], 0), build_utxo(confirmed_artificial))  
        self.assertEqual(get_balance(self.alice_artificial, confirmed_artificial), 70)  
        self.assertEqual(get_balance(self.bob_artificial, confirmed_artificial), 30)  

    def test_transfer_rejects_insufficient_funds_artificial(self):  
        with self.assertRaisesRegex(ValueError, "Insufficient funds"):  
            self.make_transfer_artificial(500)  

    def test_transfer_rejects_pending_and_spent_inputs_artificial(self):  
        first_artificial = self.make_transfer_artificial(30)  
        second_artificial = self.make_transfer_artificial(20)  
        with self.assertRaisesRegex(ValueError, "Input already pending"):  
            validate_transfer(second_artificial, self.blocks_artificial, [first_artificial])  

        confirmed_artificial = self.blocks_artificial + [{"transactions": [first_artificial]}]  
        with self.assertRaisesRegex(ValueError, "Input not found or already spent"):  
            validate_transfer(second_artificial, confirmed_artificial, [])  


class ProofOfStakeTests_generated(unittest.TestCase):  
    def setUp(self):  
        folder_artificial = TemporaryDirectory()  
        self.addCleanup(folder_artificial.cleanup)  
        self.chain_path_artificial = Path(folder_artificial.name) / "chain-pos.json"  
        self.wallet_path_artificial = Path(folder_artificial.name) / "wallet.json"  
        chain_artificial = pos_chain.init_chain(self.chain_path_artificial, self.wallet_path_artificial)  
        self.genesis_artificial = chain_artificial["blocks"][0]  
        self.genesis_tx_artificial = self.genesis_artificial["transactions"][0]  
        self.validator_artificial = self.genesis_tx_artificial["outputs"][0]["address"]  

    def test_genesis_is_unsigned_and_locks_initial_stake_artificial(self):  
        self.assertEqual(self.genesis_artificial["number"], 0)  
        self.assertIsNone(self.genesis_artificial["validator"])  
        self.assertIsNone(self.genesis_artificial["signature"])  
        self.assertEqual(self.genesis_tx_artificial["type"], "genesis")  
        self.assertEqual(pos_chain.get_stakes([self.genesis_artificial]), {self.validator_artificial: 50})  

    def test_validator_selection_respects_weight_boundaries_artificial(self):  
        stakes_artificial = {"Carol": 20, "Bob": 30, "Alice": 50}  
        cases_artificial = ((0, "Alice"), (49, "Alice"), (50, "Bob"), (79, "Bob"), (80, "Carol"), (99, "Carol"))  
        for ticket_artificial, expected_artificial in cases_artificial:  
            with self.subTest(ticket=ticket_artificial):  
                with patch.object(pos_chain, "sha256", return_value=f"{ticket_artificial:064x}"):  
                    self.assertEqual(  
                        pos_chain.choose_validator(stakes_artificial, self.genesis_artificial["hash"], 1),  
                        expected_artificial,  
                    )  

    def test_validator_creates_signed_block_with_reward_artificial(self):  
        bob_artificial = pos_chain.register_account("Bob", self.chain_path_artificial, self.wallet_path_artificial)  
        block_artificial = pos_chain.create_block(self.chain_path_artificial, self.wallet_path_artificial)  
        self.assertEqual(block_artificial["validator"], self.validator_artificial)  
        self.assertEqual(block_artificial["previous_hash"], self.genesis_artificial["hash"])  
        rewards_artificial = [tx_artificial for tx_artificial in block_artificial["transactions"]  
                              if tx_artificial["type"] == "reward"]  
        self.assertEqual(len(rewards_artificial), 1)  
        self.assertEqual(rewards_artificial[0]["outputs"], [{"address": self.validator_artificial, "amount": 10}])  

        chain_artificial = pos_chain.load_chain(self.chain_path_artificial)  
        self.assertEqual(chain_artificial["pending"], [])  
        self.assertEqual(get_balance(bob_artificial, chain_artificial["blocks"]), 100)  
        self.assertEqual(pos_chain.verify_chain(chain_artificial), "Blockchain is valid")  

    def test_stake_applies_after_its_block_and_unstake_unlocks_coins_artificial(self):  
        bob_artificial = pos_chain.register_account("Bob", self.chain_path_artificial, self.wallet_path_artificial)  
        pos_chain.create_block(self.chain_path_artificial, self.wallet_path_artificial)  
        blocks_artificial = pos_chain.load_chain(self.chain_path_artificial)["blocks"]  
        key_artificial = pos_chain.find_private_key(bob_artificial, self.wallet_path_artificial)  
        stake_artificial = create_stake(bob_artificial, 50, blocks_artificial, key_artificial)  
        pos_chain.add_pending(stake_artificial, self.chain_path_artificial)  

        block_artificial = pos_chain.create_block(self.chain_path_artificial, self.wallet_path_artificial)  
        self.assertEqual(block_artificial["validator"], self.validator_artificial)  
        blocks_artificial = pos_chain.load_chain(self.chain_path_artificial)["blocks"]  
        self.assertEqual(pos_chain.get_stakes(blocks_artificial), {self.validator_artificial: 50, bob_artificial: 50})  

        unstake_artificial = create_unstake(bob_artificial, stake_artificial["id"], 0, blocks_artificial, key_artificial)  
        pos_chain.add_pending(unstake_artificial, self.chain_path_artificial)  
        pos_chain.create_block(self.chain_path_artificial, self.wallet_path_artificial)  
        chain_artificial = pos_chain.load_chain(self.chain_path_artificial)  
        self.assertEqual(pos_chain.get_stakes(chain_artificial["blocks"]), {self.validator_artificial: 50})  
        released_artificial = build_utxo(chain_artificial["blocks"])[(unstake_artificial["id"], 0)]  
        self.assertEqual(released_artificial["amount"], 50)  
        self.assertFalse(released_artificial.get("locked", False))  
        self.assertEqual(pos_chain.verify_chain(chain_artificial), "Blockchain is valid")  

    def test_cannot_unstake_last_validator_artificial(self):  
        key_artificial = pos_chain.find_private_key(self.validator_artificial, self.wallet_path_artificial)  
        unstake_artificial = create_unstake(  
            self.validator_artificial, self.genesis_tx_artificial["id"], 0, [self.genesis_artificial], key_artificial,  
        )  
        with self.assertRaisesRegex(ValueError, "Cannot unstake the last stake"):  
            pos_chain.add_pending(unstake_artificial, self.chain_path_artificial)  

    def test_verifier_rejects_changed_reward_amount_artificial(self):  
        pos_chain.create_block(self.chain_path_artificial, self.wallet_path_artificial)  
        chain_artificial = pos_chain.load_chain(self.chain_path_artificial)  
        self.assertEqual(pos_chain.verify_chain(chain_artificial), "Blockchain is valid")  
        chain_artificial["blocks"][1]["transactions"][0]["outputs"][0]["amount"] = 11  
        self.assertEqual(pos_chain.verify_chain(chain_artificial), "Block 1: Invalid transaction id")  
