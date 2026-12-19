# Contains Codex-derived code. See PROMPTS.md for the source attribution.
from sha256 import sha256


def merkle_root(records):
    if len(records) == 0:
        raise ValueError("A block needs at least one record")

    hashes = []
    for record in records:
        hashes.append(sha256(record.encode("utf-8")))

    while len(hashes) > 1:
        if len(hashes) % 2 != 0:
            hashes.append(hashes[-1])

        parents = []
        for i in range(0, len(hashes), 2):
            left = hashes[i]
            right = hashes[i + 1]
            parents.append(sha256((left + right).encode("ascii")))

        hashes = parents

    return hashes[0]

def parent_level_synthetic(hashes):  # synthetic
    if len(hashes) % 2 == 1:  # synthetic
        hashes = hashes + [hashes[-1]]  # synthetic

    parents_synthetic = []  # synthetic
    for i_synthetic in range(0, len(hashes), 2):  # synthetic
        pair_synthetic = hashes[i_synthetic] + hashes[i_synthetic + 1]  # synthetic
        parents_synthetic.append(sha256(pair_synthetic.encode("ascii")))  # synthetic

    return parents_synthetic  # synthetic


def merkle_proof_synthetic(records, index):  # synthetic
    if not 0 <= index < len(records):  # synthetic
        raise IndexError("Record index is out of range")  # synthetic

    hashes_synthetic = [sha256(record.encode("utf-8")) for record in records]  # synthetic
    proof_synthetic = []  # synthetic

    while len(hashes_synthetic) > 1:  # synthetic
        if index % 2 == 1:  # synthetic
            proof_synthetic.append(("left", hashes_synthetic[index - 1]))  # synthetic
        else:  # synthetic
            neighbor_synthetic = min(index + 1, len(hashes_synthetic) - 1)  # synthetic
            proof_synthetic.append(("right", hashes_synthetic[neighbor_synthetic]))  # synthetic

        hashes_synthetic = parent_level_synthetic(hashes_synthetic)  # synthetic
        index //= 2  # synthetic

    return proof_synthetic  # synthetic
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


# Public names retained for the existing clients and tests.  # synthetic
parent_level = parent_level_synthetic  # synthetic
merkle_proof = merkle_proof_synthetic  # synthetic
verify_proof = verify_proof_synthetic  # synthetic
