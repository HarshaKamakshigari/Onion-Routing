# import json
# import base64
# from Crypto.Cipher import AES
# from Crypto.PublicKey import RSA
# from Crypto.Cipher import PKCS1_OAEP
# from Crypto.Util.Padding import unpad

# # Load RSA private key for Node 2
# with open("keys/node2_private.pem", "rb") as key_file:
#     private_key = RSA.import_key(key_file.read())

# # Read payload from previous node
# with open("payload_node2.json", "r") as f:
#     payload = json.load(f)

# # Decode the symmetric AES key using RSA
# encrypted_key = base64.b64decode(payload["keys"]["node2"])
# cipher_rsa = PKCS1_OAEP.new(private_key)
# session_key = cipher_rsa.decrypt(encrypted_key)

# # Decrypt ciphertext using AES
# iv = base64.b64decode(payload["ivs"]["node2"])
# ciphertext = base64.b64decode(payload["ciphertext"])

# cipher_aes = AES.new(session_key, AES.MODE_CBC, iv)
# decrypted_data = cipher_aes.decrypt(ciphertext)

# try:
#     # Remove padding and decode
#     unpadded = unpad(decrypted_data, AES.block_size).decode("utf-8")
#     print("🔓 Decrypted Layer (Raw):")
#     print(repr(unpadded))

#     # No json.loads! Just forward this base64 string as is
#     next_payload = {
#         "ciphertext": unpadded
#     }

# except Exception as e:
#     print("🚨 Decryption failed:", e)
#     exit(1)

# # Forward to Node 3
# print("\n➡️ Forwarding to Node 3:\n")
# print(json.dumps(next_payload, indent=4))

# # Write to payload for node 3
# with open("payload3.json", "w") as f:
#     json.dump(next_payload, f)
# import json
# import base64
# import socket
# from Crypto.Cipher import AES
# from Crypto.PublicKey import RSA
# from Crypto.Cipher import PKCS1_OAEP
# from Crypto.Util.Padding import unpad

# def decrypt_layer(data):
#     # Load private RSA key
#     with open("keys/node2_private.pem", "rb") as key_file:
#         private_key = RSA.import_key(key_file.read())

#     # Extract and decode encrypted AES key
#     encrypted_key = base64.b64decode(data["keys"]["node2"])
#     cipher_rsa = PKCS1_OAEP.new(private_key)
#     session_key = cipher_rsa.decrypt(encrypted_key)

#     # Decrypt AES ciphertext
#     iv = base64.b64decode(data["ivs"]["node2"])
#     ciphertext = base64.b64decode(data["ciphertext"])

#     cipher_aes = AES.new(session_key, AES.MODE_CBC, iv)
#     decrypted_data = cipher_aes.decrypt(ciphertext)

#     try:
#         unpadded = unpad(decrypted_data, AES.block_size).decode("utf-8")
#         print("🔓 Decrypted Layer (Raw):")
#         print(repr(unpadded))

#         return {
#             "ciphertext": unpadded
#         }

#     except Exception as e:
#         print("🚨 Decryption failed:", e)
#         return None

# def send_to_node3(data):
#     HOST = 'localhost'
#     PORT = 5003  # Node 3 should be listening on this port
#     try:
#         with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#             s.connect((HOST, PORT))
#             s.sendall(json.dumps(data).encode())
#             print("✅ Payload sent to Node 3!")
#     except Exception as e:
#         print("🚨 Failed to send to Node 3:", e)

# def start_node2_server():
#     HOST = 'localhost'
#     PORT = 5002

#     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#         s.bind((HOST, PORT))
#         s.listen()
#         print(f"🚦 Node 2 listening on {HOST}:{PORT}...")

#         conn, addr = s.accept()
#         with conn:
#             print(f"📥 Connection from {addr}")
#             data = conn.recv(4096)

#             if not data:
#                 print("⚠️ No data received.")
#                 return

#             payload = json.loads(data.decode())
#             next_payload = decrypt_layer(payload)

#             if next_payload:
#                 # Forward to Node 3
#                 print("\n➡️ Forwarding to Node 3:\n")
#                 print(json.dumps(next_payload, indent=4))

#                 # Optional: save to file for debugging
#                 with open("payload3.json", "w") as f:
#                     json.dump(next_payload, f)

#                 # Send to Node 3
#                 send_to_node3(next_payload)

# if __name__ == "__main__":
#     start_node2_server()
# import json
# import base64
# import socket
# from Crypto.Cipher import AES
# from Crypto.PublicKey import RSA
# from Crypto.Cipher import PKCS1_OAEP
# from Crypto.Util.Padding import unpad

# def decrypt_layer(data):
#     try:
#         print("🔐 Starting decryption at Node 2...")

#         with open("keys/node2_private.pem", "rb") as key_file:
#             private_key = RSA.import_key(key_file.read())

#         if "keys" not in data or "ivs" not in data or "ciphertext" not in data:
#             raise ValueError("Missing required fields in payload.")

#         encrypted_key = base64.b64decode(data["keys"]["node2"])
#         iv = base64.b64decode(data["ivs"]["node2"])
#         ciphertext = base64.b64decode(data["ciphertext"])

#         cipher_rsa = PKCS1_OAEP.new(private_key)
#         session_key = cipher_rsa.decrypt(encrypted_key)

#         cipher_aes = AES.new(session_key, AES.MODE_CBC, iv)
#         decrypted_data = cipher_aes.decrypt(ciphertext)

#         unpadded = unpad(decrypted_data, AES.block_size).decode("utf-8")
#         print("🔓 Decrypted Layer (Raw):")
#         print(repr(unpadded))

#         # Return as parsed JSON
#         inner_payload = json.loads(unpadded)
#         return inner_payload

#     except Exception as e:
#         print("🚨 Decryption failed at Node 2:", e)
#         return None

# def send_to_node3(data):
#     HOST = 'localhost'
#     PORT = 5003
#     try:
#         with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#             s.connect((HOST, PORT))
#             s.sendall(json.dumps(data).encode())
#             print("✅ Payload sent to Node 3!")
#     except Exception as e:
#         print("🚨 Failed to send to Node 3:", e)

# def start_node2_server():
#     HOST = 'localhost'
#     PORT = 5002

#     with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#         s.bind((HOST, PORT))
#         s.listen()
#         print(f"🚦 Node 2 listening on {HOST}:{PORT}...")

#         conn, addr = s.accept()
#         with conn:
#             print(f"📥 Connection from {addr}")
#             data = conn.recv(4096)

#             if not data:
#                 print("⚠️ No data received.")
#                 return

#             try:
#                 payload = json.loads(data.decode())
#                 next_payload = decrypt_layer(payload)

#                 if next_payload:
#                     print("\n➡️ Forwarding to Node 3...\n")
#                     print(json.dumps(next_payload, indent=4))
#                     send_to_node3(next_payload)

#             except json.JSONDecodeError:
#                 print("🚨 Received invalid JSON from Node 1.")

# if __name__ == "__main__":
#     start_node2_server()
import json
import base64
import socket
from Crypto.Cipher import AES
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Util.Padding import unpad

def decrypt_layer(data):
    try:
        print("🔐 Starting decryption at Node 2...")

        with open("keys/node2_private.pem", "rb") as key_file:
            private_key = RSA.import_key(key_file.read())

        encrypted_key = base64.b64decode(data["keys"]["node2"])
        iv = base64.b64decode(data["ivs"]["node2"])
        ciphertext = base64.b64decode(data["ciphertext"])

        cipher_rsa = PKCS1_OAEP.new(private_key)
        session_key = cipher_rsa.decrypt(encrypted_key)

        cipher_aes = AES.new(session_key, AES.MODE_CBC, iv)
        decrypted_data = cipher_aes.decrypt(ciphertext)

        unpadded = unpad(decrypted_data, AES.block_size).decode("utf-8")
        print("🔓 Decrypted Layer (Raw):")
        print(repr(unpadded))

        inner_payload = json.loads(unpadded)
        print("\n🪵 Payload to send to Node 3:")
        print(json.dumps(inner_payload, indent=4))

        return inner_payload

    except Exception as e:
        print("🚨 Decryption failed at Node 2:", e)
        return None

def send_to_node3(data):
    HOST = 'localhost'
    PORT = 5003
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((HOST, PORT))
            s.sendall(json.dumps(data).encode())
            print("✅ Payload sent to Node 3!")
    except Exception as e:
        print("🚨 Failed to send to Node 3:", e)

def start_node2_server():
    HOST = 'localhost'
    PORT = 5002

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"🚦 Node 2 listening on {HOST}:{PORT}...")

        conn, addr = s.accept()
        with conn:
            print(f"📥 Connection from {addr}")
            data = conn.recv(4096)

            if not data:
                print("⚠️ No data received.")
                return

            try:
                payload = json.loads(data.decode())
                next_payload = decrypt_layer(payload)

                if next_payload:
                    print("\n➡️ Forwarding to Node 3...\n")
                    send_to_node3(next_payload)

            except json.JSONDecodeError:
                print("🚨 Received invalid JSON from Node 1.")

if __name__ == "__main__":
    start_node2_server()
