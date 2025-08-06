# import json
# import base64
# from Crypto.Cipher import AES
# from Crypto.PublicKey import RSA
# from Crypto.Cipher import PKCS1_OAEP
# from Crypto.Util.Padding import unpad

# # Load RSA private key for Node 3
# with open("keys/node3_private.pem", "rb") as key_file:
#     private_key = RSA.import_key(key_file.read())

# # Read payload from Node 2
# with open("payload3.json", "r") as f:
#     payload = json.load(f)

# # Decode encrypted AES key (base64) for node3
# with open("payload_node2.json", "r") as f2:
#     previous_full_payload = json.load(f2)

# encrypted_key_b64 = previous_full_payload["keys"]["node3"]
# iv_b64 = previous_full_payload["ivs"]["node3"]

# encrypted_key = base64.b64decode(encrypted_key_b64)
# iv = base64.b64decode(iv_b64)

# # Decrypt AES key using RSA private key
# cipher_rsa = PKCS1_OAEP.new(private_key)
# session_key = cipher_rsa.decrypt(encrypted_key)

# # Decrypt the final ciphertext
# ciphertext = base64.b64decode(payload["ciphertext"])
# cipher_aes = AES.new(session_key, AES.MODE_CBC, iv)
# decrypted_data = cipher_aes.decrypt(ciphertext)

# try:
#     final_message = unpad(decrypted_data, AES.block_size).decode("utf-8")
#     print("✅ Final Message Received:")
#     print(final_message)

# except Exception as e:
#     print("🚨 Decryption or unpadding failed:", e)
# import json
# import base64
# import socket
# from Crypto.Cipher import AES, PKCS1_OAEP
# from Crypto.PublicKey import RSA
# from Crypto.Util.Padding import unpad

# def decrypt_final_layer(encrypted_payload, full_payload):
#     try:
#         # Load RSA private key
#         with open("keys/node3_private.pem", "rb") as key_file:
#             private_key = RSA.import_key(key_file.read())

#         # Extract and decode AES key and IV
#         encrypted_key = base64.b64decode(full_payload["keys"]["node3"])
#         iv = base64.b64decode(full_payload["ivs"]["node3"])

#         cipher_rsa = PKCS1_OAEP.new(private_key)
#         session_key = cipher_rsa.decrypt(encrypted_key)

#         # Decode ciphertext and decrypt
#         ciphertext = base64.b64decode(encrypted_payload["ciphertext"])
#         cipher_aes = AES.new(session_key, AES.MODE_CBC, iv)
#         decrypted_data = cipher_aes.decrypt(ciphertext)

#         final_message = unpad(decrypted_data, AES.block_size).decode("utf-8")
#         print("✅ Final Message Received:")
#         print(final_message)

#     except Exception as e:
#         print("🚨 Decryption or unpadding failed:", e)

# def start_node3_server():
#     HOST = 'localhost'
#     PORT = 5003

#     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#         s.bind((HOST, PORT))
#         s.listen()
#         print(f"🚦 Node 3 listening on {HOST}:{PORT}...")

#         conn, addr = s.accept()
#         with conn:
#             print(f"📥 Connection from {addr}")
#             data = conn.recv(4096)

#             if not data:
#                 print("⚠️ No data received.")
#                 return

#             try:
#                 received_json = json.loads(data.decode())
#             except json.JSONDecodeError:
#                 print("🚨 Invalid JSON received!")
#                 return

#             # Full payload is needed to get node3's AES key and IV
#             try:
#                 with open("payload_node2.json", "r") as f:
#                     previous_full_payload = json.load(f)
#             except FileNotFoundError:
#                 print("🚨 'payload_node2.json' not found!")
#                 return

#             decrypt_final_layer(received_json, previous_full_payload)

# if __name__ == "__main__":
#     start_node3_server()
import json
import base64
import socket
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Util.Padding import unpad

def decrypt_final_layer(payload):
    try:
        with open("keys/node3_private.pem", "rb") as key_file:
            private_key = RSA.import_key(key_file.read())

        encrypted_key = base64.b64decode(payload["keys"]["node3"])
        iv = base64.b64decode(payload["ivs"]["node3"])
        ciphertext = base64.b64decode(payload["ciphertext"])

        cipher_rsa = PKCS1_OAEP.new(private_key)
        session_key = cipher_rsa.decrypt(encrypted_key)

        cipher_aes = AES.new(session_key, AES.MODE_CBC, iv)
        decrypted_data = cipher_aes.decrypt(ciphertext)

        final_message = unpad(decrypted_data, AES.block_size).decode("utf-8")
        print("✅ Final Message Received:")
        print(final_message)

    except Exception as e:
        print("🚨 Decryption or unpadding failed:", e)

def start_node3_server():
    HOST = 'localhost'
    PORT = 5003

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"🚦 Node 3 listening on {HOST}:{PORT}...")

        conn, addr = s.accept()
        with conn:
            print(f"📥 Connection from {addr}")
            data = conn.recv(4096)

            if not data:
                print("⚠️ No data received.")
                return

            try:
                payload = json.loads(data.decode())
                decrypt_final_layer(payload)
            except json.JSONDecodeError:
                print("🚨 Invalid JSON received!")

if __name__ == "__main__":
    start_node3_server()
