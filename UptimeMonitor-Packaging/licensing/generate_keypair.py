"""
ONE-TIME SETUP: generate the license signing keypair.

Run this ONCE. It creates:
  - license_private.pem  → KEEP SECRET. Never ship it. Used only by you to sign keys.
  - license_public.txt   → the public key to embed in the app (app verifies with it).

If you lose the private key you can't issue new keys that validate against the
app's embedded public key, so back it up somewhere safe.
"""
from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization
import base64
import os

HERE = os.path.dirname(os.path.abspath(__file__))

def main():
    priv_path = os.path.join(HERE, "license_private.pem")
    if os.path.exists(priv_path):
        print("license_private.pem already exists — refusing to overwrite.")
        print("Delete it manually first if you really want a new keypair")
        print("(note: a new keypair invalidates all keys issued with the old one).")
        return

    private_key = ed25519.Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    # Save private key (PEM) — SECRET
    pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    with open(priv_path, "wb") as f:
        f.write(pem)

    # Save public key as base64 raw bytes — this goes into the app
    raw_pub = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    pub_b64 = base64.b64encode(raw_pub).decode()
    with open(os.path.join(HERE, "license_public.txt"), "w") as f:
        f.write(pub_b64)

    print("Keypair generated.")
    print("  license_private.pem  (KEEP SECRET, back it up, never ship)")
    print("  license_public.txt   (embed this in the app)")
    print()
    print("Public key (base64):")
    print(pub_b64)

if __name__ == "__main__":
    main()
