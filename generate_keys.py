from Crypto.PublicKey import RSA
import os

def generate_and_save_keys(node_name):
    key = RSA.generate(2048)

    private_key = key.export_key()
    public_key = key.publickey().export_key()

    os.makedirs("keys", exist_ok=True)

    with open(f"keys/{node_name}_private.pem", "wb") as priv_file:
        priv_file.write(private_key)

    with open(f"keys/{node_name}_public.pem", "wb") as pub_file:
        pub_file.write(public_key)

nodes = ['node1', 'node2', 'node3']

for node in nodes:
    generate_and_save_keys(node)

print("✅ RSA key pairs generated for all nodes.")
