import random
import secrets


def mod_exp(base, exponent, modulus):
    result = 1
    base = base % modulus
    while exponent > 0:
        if exponent % 2 == 1:
            result = (result * base) % modulus
        base = (base * base) % modulus
        exponent = exponent // 2
    return result


def gcd(a, b):
    while b != 0:
        a, b = b, a % b
    return a


def extended_gcd(a, b):
    x1, y1 = 1, 0
    x2, y2 = 0, 1
    while b != 0:
        q = a // b
        a, b = b, a - q * b
        x1, x2 = x2, x1 - q * x2
        y1, y2 = y2, y1 - q * y2
    return a, x1, y1


def mod_inverse(e, phi):
    g, x, y = extended_gcd(e, phi)
    if g != 1:
        return None
    return x % phi


def decompose(n):
    d = n - 1
    s = 0
    while d % 2 == 0:
        d = d // 2
        s = s + 1
    return d, s


def miller_rabin_round(n, base):
    d, s = decompose(n)
    remainder = mod_exp(base, d, n)
    if remainder == 1 or remainder == n - 1:
        return True
    for i in range(s - 1):
        remainder = (remainder * remainder) % n
        if remainder == n - 1:
            return True
    return False


def is_probable_prime(n, rounds=10):
    if n < 2:
        return False
    if n == 2 or n == 3:
        return True
    if n % 2 == 0:
        return False
    for i in range(rounds):
        base = random.randint(2, n - 2)
        if not miller_rabin_round(n, base):
            return False
    return True


def generate_prime():
    while True:
        number = secrets.randbits(255) + 2 ** 255   # 256 бит
        if number % 2 == 0:
            number = number + 1
        if is_probable_prime(number):
            return number


def generate_keys():
    e = 65537
    while True:
        p = generate_prime()
        q = generate_prime()
        if p == q:
            continue
        n = p * q
        phi = (p - 1) * (q - 1)
        if n.bit_length() < 512 or gcd(e, phi) != 1:
            continue
        d = mod_inverse(e, phi)
        return (e, n), (d, n)


def encrypt(text, public_key):
    e, n = public_key
    data = text.encode("utf-8")
    size = (n.bit_length() - 1) // 8
    result = []
    for i in range(0, len(data), size):
        chunk = data[i:i + size]
        number = int.from_bytes(chunk, "big")
        result.append((mod_exp(number, e, n), len(chunk)))
    return result


def decrypt(encrypted, private_key):
    d, n = private_key
    data = b""
    for cipher, length in encrypted:
        number = mod_exp(cipher, d, n)
        data = data + number.to_bytes(length, "big")
    return data.decode("utf-8")