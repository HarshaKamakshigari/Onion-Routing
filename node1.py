# from Crypto.PublicKey import RSA
# from Crypto.Cipher import PKCS1_OAEP, AES
# from Crypto.Util.Padding import unpad
# import base64
# import json

# def load_private_key(path):
#     with open(path, "rb") as f:
#         key = RSA.import_key(f.read())
#         return PKCS1_OAEP.new(key)

# def decrypt_with_aes(ciphertext_b64, key, iv_b64):
#     ciphertext = base64.b64decode(ciphertext_b64)
#     iv = base64.b64decode(iv_b64)
#     cipher = AES.new(key, AES.MODE_CBC, iv)
#     pt = unpad(cipher.decrypt(ciphertext), AES.block_size)
#     return pt.decode()

# def decrypt_node1_layer(payload):
#     # Load payload
#     ciphertext = payload["ciphertext"]
#     iv1 = payload["ivs"]["node1"]
#     enc_key1 = base64.b64decode(payload["keys"]["node1"])

#     # Decrypt AES key using Node1's private RSA key
#     rsa_cipher = load_private_key("keys/node1_private.pem")
#     aes_key1 = rsa_cipher.decrypt(enc_key1)

#     # Decrypt ciphertext layer with AES key
#     decrypted = decrypt_with_aes(ciphertext, aes_key1, iv1)

#     # Forward to next node
#     return {
#         "ciphertext": decrypted,
#         "keys": {
#             "node2": payload["keys"]["node2"],
#             "node3": payload["keys"]["node3"]
#         },
#         "ivs": {
#             "node2": payload["ivs"]["node2"],
#             "node3": payload["ivs"]["node3"]
#         }
#     }

# # 🧪 Run the node
# if __name__ == "__main__":
#     with open("payload.json", "r") as f:
#         data = json.load(f)
    
#     next_payload = decrypt_node1_layer(data)
#     print("\n➡️ Forwarding to Node 2:\n")
#     print(json.dumps(next_payload, indent=4))

#     # Optionally write to file
#     with open("payload_node2.json", "w") as out:
#         json.dump(next_payload, out, indent=4)
# import json
# import base64
# import socket
# from Crypto.PublicKey import RSA
# from Crypto.Cipher import PKCS1_OAEP, AES
# from Crypto.Util.Padding import unpad

# def load_private_key(path):
#     with open(path, "rb") as f:
#         key = RSA.import_key(f.read())
#         return PKCS1_OAEP.new(key)

# def decrypt_with_aes(ciphertext_b64, key, iv_b64):
#     ciphertext = base64.b64decode(ciphertext_b64)
#     iv = base64.b64decode(iv_b64)
#     cipher = AES.new(key, AES.MODE_CBC, iv)
#     pt = unpad(cipher.decrypt(ciphertext), AES.block_size)
#     return pt.decode()

# def decrypt_node1_layer(payload):
#     ciphertext = payload["ciphertext"]
#     iv1 = payload["ivs"]["node1"]
#     enc_key1 = base64.b64decode(payload["keys"]["node1"])

#     # Decrypt AES key with Node1's RSA private key
#     rsa_cipher = load_private_key("keys/node1_private.pem")
#     aes_key1 = rsa_cipher.decrypt(enc_key1)

#     # Decrypt ciphertext with AES
#     decrypted = decrypt_with_aes(ciphertext, aes_key1, iv1)

#     # Forward to next node
#     return {
#         "ciphertext": decrypted,
#         "keys": {
#             "node2": payload["keys"]["node2"],
#             "node3": payload["keys"]["node3"]
#         },
#         "ivs": {
#             "node2": payload["ivs"]["node2"],
#             "node3": payload["ivs"]["node3"]
#         }
#     }

# def send_to_node2(data):
#     HOST = 'localhost'
#     PORT = 5002  # Node2 will listen on this port
#     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#         s.connect((HOST, PORT))
#         s.sendall(json.dumps(data).encode())
#         print("✅ Payload sent to Node 2!")

# if __name__ == "__main__":
#     with open("payload.json", "r") as f:
#         data = json.load(f)
    
#     next_payload = decrypt_node1_layer(data)
    
#     print("\n➡️ Forwarding to Node 2:\n")
#     print(json.dumps(next_payload, indent=4))

#     # Send to Node 2 via socket
#     send_to_node2(next_payload)
import json
import base64
import socket
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad

def encrypt_message(message, public_key_path):
    with open(public_key_path, "rb") as key_file:
        public_key = RSA.import_key(key_file.read())

    session_key = get_random_bytes(16)
    iv = get_random_bytes(16)

    cipher_aes = AES.new(session_key, AES.MODE_CBC, iv)
    ciphertext = cipher_aes.encrypt(pad(message.encode(), AES.block_size))

    cipher_rsa = PKCS1_OAEP.new(public_key)
    encrypted_key = cipher_rsa.encrypt(session_key)

    return {
        "ciphertext": base64.b64encode(ciphertext).decode(),
        "key": base64.b64encode(encrypted_key).decode(),
        "iv": base64.b64encode(iv).decode()
    }

def build_onion(message):
    # Final Layer (Node 3)
    layer3 = encrypt_message(message, "keys/node3_public.pem")

    # Middle Layer (Node 2)
    layer2_payload = json.dumps({
        "ciphertext": layer3["ciphertext"],
        "keys": {
            "node3": layer3["key"]
        },
        "ivs": {
            "node3": layer3["iv"]
        }
    })
    layer2 = encrypt_message(layer2_payload, "keys/node2_public.pem")

    # Final payload to Node 2
    final_payload = {
        "ciphertext": layer2["ciphertext"],
        "keys": {
            "node2": layer2["key"]
        },
        "ivs": {
            "node2": layer2["iv"]
        }
    }

    return final_payload

def send_to_node2(payload):
    HOST = 'localhost'
    PORT = 5002

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        s.sendall(json.dumps(payload).encode())
        print("📤 Payload sent to Node 2.")

if __name__ == "__main__":
    message = input("💬 Enter your anonymous message: ")
    onion = build_onion(message)
    send_to_node2(onion)
