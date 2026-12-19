INITIAL_HASH = (
    0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A,
    0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19,
)

ROUND_CONSTANTS = (
    0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5,
    0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
    0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3,
    0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
    0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC,
    0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
    0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7,
    0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
    0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13,
    0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
    0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3,
    0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
    0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5,
    0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
    0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208,
    0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
)

def pad(data):
    # длина сообщения в битах
    bit_length = len(data) * 8

    # добавляем байт 0x80 (это бит "1" и семь нулей)
    padded = data + b"\x80"

    # добиваем нулями, пока длина не станет 56 по модулю 64
    zeros = (56 - len(padded)) % 64
    padded += b"\x00" * zeros

    # длину в битах раскладываем на 8 байт вручную, старший байт первым
    length_bytes = b""
    for i in range(7, -1, -1):
        length_bytes += bytes([(bit_length >> (i * 8)) & 0xFF])
    padded += length_bytes

    return padded

def block_words(block):
    words = []

    for i in range(16):
        start = i * 4

        b0 = block[start]
        b1 = block[start + 1]
        b2 = block[start + 2]
        b3 = block[start + 3]

        word = (b0 << 24) | (b1 << 16) | (b2 << 8) | b3
        words.append(word)

    return words

def rotr32(value, n):
    right = value >> n
    left = value << (32 - n)
    return (right | left) & 0xFFFFFFFF

def expand_words(words):
    w = list(words)

    for t in range(16, 64):
        a = w[t - 15]
        b = w[t - 2]

        s0 = rotr32(a, 7) ^ rotr32(a, 18) ^ (a >> 3)
        s1 = rotr32(b, 17) ^ rotr32(b, 19) ^ (b >> 10)

        new_word = w[t - 16] + s0 + w[t - 7] + s1
        w.append(new_word & 0xFFFFFFFF)

    return w

def compress_block(state, words):
    mask = 0xFFFFFFFF
    a, b, c, d, e, f, g, h = state

    for t in range(64):
        S1 = rotr32(e, 6) ^ rotr32(e, 11) ^ rotr32(e, 25)
        ch = (e & f) ^ (~e & g)
        temp1 = (h + S1 + ch + ROUND_CONSTANTS[t] + words[t]) & mask

        S0 = rotr32(a, 2) ^ rotr32(a, 13) ^ rotr32(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        temp2 = (S0 + maj) & mask

        h = g
        g = f
        f = e
        e = (d + temp1) & mask
        d = c
        c = b
        b = a
        a = (temp1 + temp2) & mask

    result = []
    for old, new in zip(state, (a, b, c, d, e, f, g, h)):
        result.append((old + new) & mask)

    return result
def sha256(data):
    padded = pad(data)
    state = list(INITIAL_HASH)

    for i in range(0, len(padded), 64):
        block = padded[i:i + 64]
        w = block_words(block)
        w = expand_words(w)
        state = compress_block(state, w)

    result = ""
    for word in state:
        result += format(word, "08x")

    return result
