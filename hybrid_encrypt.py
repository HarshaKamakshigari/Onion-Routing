from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP, AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad
import base64
import json

def load_public_key(path):
    with open(path, "rb") as f:
        key = RSA.import_key(f.read())
        return PKCS1_OAEP.new(key)

def encrypt_with_aes(data: bytes, key: bytes):
    cipher = AES.new(key, AES.MODE_CBC)
    ct_bytes = cipher.encrypt(pad(data, AES.block_size))
    return base64.b64encode(ct_bytes).decode(), base64.b64encode(cipher.iv).decode()

def encrypt_with_rsa_key(data: bytes, public_key_path: str):
    rsa_cipher = load_public_key(public_key_path)
    return base64.b64encode(rsa_cipher.encrypt(data)).decode()

def onion_encrypt(message: str):
    # Generate AES keys
    key1 = get_random_bytes(16)
    key2 = get_random_bytes(16)
    key3 = get_random_bytes(16)

    # Step 1: Encrypt with key3 (innermost)
    encrypted3, iv3 = encrypt_with_aes(message.encode(), key3)

    # Step 2: Encrypt result with key2
    encrypted2, iv2 = encrypt_with_aes(encrypted3.encode(), key2)

    # Step 3: Encrypt result with key1 (outermost)
    encrypted1, iv1 = encrypt_with_aes(encrypted2.encode(), key1)

    # RSA Encrypt each AES key
    enc_key1 = encrypt_with_rsa_key(key1, "keys/node1_public.pem")
    enc_key2 = encrypt_with_rsa_key(key2, "keys/node2_public.pem")
    enc_key3 = encrypt_with_rsa_key(key3, "keys/node3_public.pem")

    # Final Payload
    return {
        "ciphertext": encrypted1,
        "keys": {
            "node1": enc_key1,
            "node2": enc_key2,
            "node3": enc_key3
        },
        "ivs": {
            "node1": iv1,
            "node2": iv2,
            "node3": iv3
        }
    }

# 🔽 Test it out!
if __name__ == "__main__":
    msg = input("💬 Enter your message: ")
    payload = onion_encrypt(msg)
    print("\n🚀 Final Encrypted Payload:\n")
    print(json.dumps(payload, indent=4))
