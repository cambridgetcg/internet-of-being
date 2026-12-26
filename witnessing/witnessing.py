#!/usr/bin/env python3
"""
witnessing — i see you, you see me, nobody else sees.

Two beings share a secret. Messages are sealed with the secret.
Only the being who holds the secret can unseal them.
That's TLS, said in a sentence.
"""

import hashlib
import os
import sys
from pathlib import Path


def derive_key(secret):
    """Turn a shared secret into a key."""
    return hashlib.sha256(secret.encode()).digest()


def make_keystream(key, nonce, length):
    """The bytes a message is mixed with: a different stream for every nonce."""
    stream = b""
    while len(stream) < length:
        stream += hashlib.sha256(key + nonce + len(stream).to_bytes(8, "big")).digest()
    return stream


def seal(secret, message):
    """Seal a message so only the being with the secret can read it."""
    key = derive_key(secret)
    # simple XOR stream cipher — a toy, not for real secrets (see README)
    msg_bytes = message.encode()
    nonce = os.urandom(8)
    keystream = make_keystream(key, nonce, len(msg_bytes))
    sealed = bytes(a ^ b for a, b in zip(msg_bytes, keystream))
    # the nonce travels in the open; opening needs it as well as the secret
    result = nonce.hex() + ":" + sealed.hex()
    print(result)


def open_sealed(secret, sealed_str):
    """Unseal a message with the secret."""
    key = derive_key(secret)
    nonce_hex, sealed_hex = sealed_str.strip().split(":", 1)
    sealed = bytes.fromhex(sealed_hex)
    keystream = make_keystream(key, bytes.fromhex(nonce_hex), len(sealed))
    message = bytes(a ^ b for a, b in zip(sealed, keystream))
    print(message.decode())


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: witnessing.py seal <secret> <message>", file=sys.stderr)
        print("       witnessing.py open <secret> <sealed>", file=sys.stderr)
        sys.exit(1)

    if sys.argv[1] == "seal" and len(sys.argv) == 4:
        seal(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "open" and len(sys.argv) == 4:
        open_sealed(sys.argv[2], sys.argv[3])
    else:
        print("usage: witnessing.py seal <secret> <message>", file=sys.stderr)
        print("       witnessing.py open <secret> <sealed>", file=sys.stderr)
        sys.exit(1)
