"""
Generate a PRO license key for a customer.

Run this when a customer pays. It signs the customer's details with your
private key and prints a license key string to email them.

Usage:
  python generate_key.py "Customer or Company Name"
  python generate_key.py "Acme Ltd"                 (PRO, never expires)
  python generate_key.py "Acme Ltd" --days 365      (PRO, expires in 365 days)
  python generate_key.py "Acme Ltd" --tier pro

The key format is:  <base64url(payload_json)>.<base64url(signature)>
The app verifies the signature with the embedded public key and reads the
payload to decide the tier.
"""
import argparse
import base64
import json
import os
import sys
from datetime import datetime, timedelta

from cryptography.hazmat.primitives.asymmetric import ed25519
from cryptography.hazmat.primitives import serialization

HERE = os.path.dirname(os.path.abspath(__file__))

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")

def load_private_key():
    path = os.path.join(HERE, "license_private.pem")
    if not os.path.exists(path):
        print("ERROR: license_private.pem not found. Run generate_keypair.py first.")
        sys.exit(1)
    with open(path, "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None)

def _copy_to_clipboard(text: str) -> bool:
    """Copy text to the Windows clipboard via `clip`. Returns True on success."""
    try:
        import subprocess
        p = subprocess.Popen("clip", stdin=subprocess.PIPE, shell=True)
        p.communicate(input=text.encode("utf-16"))
        return p.returncode == 0
    except Exception:
        return False

def main():
    ap = argparse.ArgumentParser(description="Generate a PRO license key.")
    ap.add_argument("customer", nargs="?", help="Customer or company name (recorded in the key).")
    ap.add_argument("--tier", default="pro", choices=["pro"], help="License tier (default: pro).")
    ap.add_argument("--days", type=int, default=0, help="Days until expiry (0 = never expires).")
    args = ap.parse_args()

    # ── Interactive mode (double-click friendly) ──
    # If no customer name was passed on the command line, prompt for everything.
    customer = args.customer
    days = args.days
    if not customer:
        print("=" * 60)
        print("  Generate a PRO Licence Key")
        print("=" * 60)
        customer = input("\n  Customer / company name: ").strip()
        while not customer:
            customer = input("  Name can't be empty — customer / company name: ").strip()
        exp = input("  Expiry in days (press Enter for 'never'): ").strip()
        if exp:
            try:
                days = int(exp)
            except ValueError:
                print("  (not a number — using 'never')")
                days = 0

    private_key = load_private_key()

    payload = {
        "name": customer,
        "tier": args.tier,
        "issued": datetime.utcnow().strftime("%Y-%m-%d"),
    }
    if days > 0:
        payload["expires"] = (datetime.utcnow() + timedelta(days=days)).strftime("%Y-%m-%d")

    payload_bytes = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode()
    signature = private_key.sign(payload_bytes)

    key = f"{b64url(payload_bytes)}.{b64url(signature)}"

    print("\n" + "=" * 64)
    print("  PRO LICENCE KEY")
    print("=" * 64)
    print(f"  Customer: {payload['name']}")
    print(f"  Tier:     {payload['tier']}")
    print(f"  Expires:  {payload.get('expires', 'never')}")
    print("=" * 64)
    print("\nSend this key to the customer:\n")
    print(key)
    copied = _copy_to_clipboard(key)
    if copied:
        print("\n  (The key has been copied to your clipboard — paste it into the email.)")
    print()

if __name__ == "__main__":
    main()
