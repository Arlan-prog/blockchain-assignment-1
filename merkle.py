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

def parent_level_synthetic(hashes):  
    if len(hashes) % 2 == 1:  
        hashes = hashes + [hashes[-1]]  

    parents_synthetic = []  
    for i_synthetic in range(0, len(hashes), 2):  
        pair_synthetic = hashes[i_synthetic] + hashes[i_synthetic + 1]  
        parents_synthetic.append(sha256(pair_synthetic.encode("ascii")))  

    return parents_synthetic  


def merkle_proof_synthetic(records, index):  
    if not 0 <= index < len(records):  
        raise IndexError("Record index is out of range")  

    hashes_synthetic = [sha256(record.encode("utf-8")) for record in records]  
    proof_synthetic = []  

    while len(hashes_synthetic) > 1:  
        if index % 2 == 1:  
            proof_synthetic.append(("left", hashes_synthetic[index - 1]))  
        else:  
            neighbor_synthetic = min(index + 1, len(hashes_synthetic) - 1)  
            proof_synthetic.append(("right", hashes_synthetic[neighbor_synthetic]))  

        hashes_synthetic = parent_level_synthetic(hashes_synthetic)  
        index //= 2  

    return proof_synthetic  
def verify_proof_synthetic(record, proof, expected_root):  
    current_synthetic = sha256(record.encode("utf-8"))  

    for side_synthetic, sibling_synthetic in proof:  
        if side_synthetic == "left":  
            pair_synthetic = sibling_synthetic + current_synthetic  
        elif side_synthetic == "right":  
            pair_synthetic = current_synthetic + sibling_synthetic  
        else:  
            return False  

        current_synthetic = sha256(pair_synthetic.encode("ascii"))  

    return current_synthetic == expected_root  


# Public names retained for the existing clients and tests.  
parent_level = parent_level_synthetic  
merkle_proof = merkle_proof_synthetic  
verify_proof = verify_proof_synthetic  
