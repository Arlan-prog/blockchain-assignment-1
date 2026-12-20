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

def parent_level(hashes):
    if len(hashes) % 2 == 1:
        hashes = hashes + [hashes[-1]]

    parents = []
    for i in range(0, len(hashes), 2):
        pair = hashes[i] + hashes[i + 1]
        parents.append(sha256(pair.encode("ascii")))

    return parents


def merkle_proof(records, index):
    if not 0 <= index < len(records):
        raise IndexError("Record index is out of range")

    hashes = [sha256(record.encode("utf-8")) for record in records]
    proof = []

    while len(hashes) > 1:
        if index % 2 == 1:
            proof.append(("left", hashes[index - 1]))
        else:
            neighbor = min(index + 1, len(hashes) - 1)
            proof.append(("right", hashes[neighbor]))

        hashes = parent_level(hashes)
        index //= 2

    return proof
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
