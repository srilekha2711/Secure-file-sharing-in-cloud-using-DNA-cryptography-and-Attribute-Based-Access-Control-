import hashlib
import os
import base64
import random

# DNA encoding mapping
DNA_MAPPING = {'00': 'A', '01': 'T', '10': 'C', '11': 'G'}
REVERSE_DNA_MAPPING = {'A': '00', 'T': '01', 'C': '10', 'G': '11'}
COMPLEMENT = {'A': 'T', 'T': 'A', 'C': 'G', 'G': 'C'}


def generate_key(password="default_key", salt=None):
    if salt is None:
        salt = b"default_salt_16b"
    return hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)


def xor_encrypt_decrypt(data_bytes, key):
    result = bytearray()
    key_length = len(key)
    for i, byte in enumerate(data_bytes):
        result.append(byte ^ key[i % key_length])
    return bytes(result)


def text_to_binary(text):
    return ''.join(format(ord(c), '08b') for c in text)


def binary_to_dna(binary_str):
    if len(binary_str) % 2 != 0:
        binary_str += '0'
    dna = ''
    for i in range(0, len(binary_str), 2):
        dna += DNA_MAPPING[binary_str[i:i + 2]]
    return dna


def dna_to_binary(dna_str):
    return ''.join(REVERSE_DNA_MAPPING[nuc] for nuc in dna_str if nuc in REVERSE_DNA_MAPPING)


def binary_to_text(binary_str):
    chars = []
    for i in range(0, len(binary_str) - len(binary_str) % 8, 8):
        byte_str = binary_str[i:i + 8]
        chars.append(chr(int(byte_str, 2)))
    return ''.join(chars)


def introduce_mutations(dna_seq, mutation_rate=0.01):
    """Randomly mutate DNA bases at mutation_rate (e.g., 0.01 = 1%)"""
    bases = ['A', 'T', 'C', 'G']
    dna_list = list(dna_seq)
    for i in range(len(dna_list)):
        if random.random() < mutation_rate:
            original = dna_list[i]
            dna_list[i] = random.choice([b for b in bases if b != original])
    return ''.join(dna_list)


def perform_crossover(dna_seq1, dna_seq2, crossover_points=1):
    """Create offspring by crossing over dna_seq1 and dna_seq2 at random points"""
    points = sorted(random.sample(range(1, min(len(dna_seq1), len(dna_seq2))), crossover_points))
    offspring = []
    last = 0
    toggle = True
    for point in points + [min(len(dna_seq1), len(dna_seq2))]:
        part = dna_seq1[last:point] if toggle else dna_seq2[last:point]
        offspring.append(part)
        toggle = not toggle
        last = point
    return ''.join(offspring)


def complementary_strand(dna_seq):
    """Return the complementary strand"""
    return ''.join(COMPLEMENT.get(nuc, nuc) for nuc in dna_seq)


def encrypt(text, password="default_key", mutation_rate=0.01, crossover_partner=None):
    salt = os.urandom(16)
    text_bytes = text.encode('latin1')
    key = generate_key(password, salt)
    xored_bytes = xor_encrypt_decrypt(text_bytes, key)
    binary_str = ''.join(format(b, '08b') for b in xored_bytes)
    dna_seq = binary_to_dna(binary_str)

    # Introduce mutations
    mutated_dna = introduce_mutations(dna_seq, mutation_rate)

    # Perform crossover with partner DNA if provided
    if crossover_partner:
        # Ensure partner DNA length matches
        partner_binary = text_to_binary(crossover_partner)
        partner_dna = binary_to_dna(partner_binary)
        crossover_dna = perform_crossover(mutated_dna, partner_dna)
    else:
        crossover_dna = mutated_dna

    # Optionally add complement strand (example: append complement)
    final_dna = crossover_dna + complementary_strand(crossover_dna)

    salt_encoded = base64.b64encode(salt).decode()
    return salt_encoded + '|' + final_dna


def decrypt(encrypted_data, password="default_key"):
    try:
        salt_encoded, final_dna = encrypted_data.split('|', 1)
        salt = base64.b64decode(salt_encoded)

        # Remove complement strand (assume half length)
        dna_len = len(final_dna) // 2
        offspring_dna = final_dna[:dna_len]

        # Note: mutations and crossover mean only approximate recovery without additional info
        # Here we assume minimal mutations and one crossover with known partner or none

        binary_str = dna_to_binary(offspring_dna)
        encrypted_bytes = bytearray()
        for i in range(0, len(binary_str), 8):
            byte_str = binary_str[i:i + 8]
            if len(byte_str) == 8:
                encrypted_bytes.append(int(byte_str, 2))

        key = generate_key(password, salt)
        decrypted_bytes = xor_encrypt_decrypt(bytes(encrypted_bytes), key)

        return decrypted_bytes.decode('latin1')
    except Exception as e:
        print(f"Decryption error: {e}")
        return ""


def encrypt_file(input_path, output_path, password="default_key", mutation_rate=0.01, crossover_partner_text=None):
    with open(input_path, 'rb') as f:
        text = f.read().decode('latin1')

    encrypted_dna = encrypt(text, password, mutation_rate, crossover_partner_text)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(encrypted_dna)
    print(f"File encrypted and saved to {output_path}")


def decrypt_file(input_path, output_path, password="default_key"):
    with open(input_path, 'r', encoding='utf-8') as f:
        encrypted_dna = f.read()
    decrypted_text = decrypt(encrypted_dna, password)
    with open(output_path, 'wb') as f:
        f.write(decrypted_text.encode('latin1'))
    print(f"File decrypted and saved to {output_path}")
