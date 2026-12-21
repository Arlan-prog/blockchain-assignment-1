from sha256 import sha256


def hash_text(text, encoding="utf-8"):
    return sha256(text.encode(encoding))


def hash_pair(left, right):
    return hash_text(left + right, "ascii")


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


def parent_level(hashes):
    if len(hashes) % 2:
        hashes = hashes + hashes[-1:]

    return [hash_pair(left, right)
            for left, right in zip(hashes[::2], hashes[1::2])]


def merkle_proof(records, index):
    if not 0 <= index < len(records):
        raise IndexError("Record index is out of range")

    level = [hash_text(record) for record in records]
    proof = []

    while len(level) > 1:
        side = "left" if index % 2 else "right"
        # XOR с 1 даёт индекс соседа: 0↔1, 2↔3 и т.д.
        sibling = min(index ^ 1, len(level) - 1)
        proof.append((side, level[sibling]))

        level = parent_level(level)
        index //= 2

    return proof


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


verify_proof = verify_proof_synthetic  # synthetic
