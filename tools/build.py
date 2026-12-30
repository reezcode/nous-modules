#!/usr/bin/env python3
"""Makes the store's index: every module in one file, signed.

    NOUS_STORE_KEY="$(cat key.pem)" tools/build.py --out site/index.json

The file is {"signature": …, "index": …}. `index` is the index as text, and `signature` is over
"nous modules index\\n" followed by that text (ECDSA P-256, SHA-256, DER in base64). Nous holds
the public key and takes nothing that isn't signed with this one.
"""

import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from store import ROOT, read_all, read_blocked

PURPOSE = b"nous modules index\n"


def openssl(*args, data):
    return subprocess.run(["openssl", *args], input=data, stdout=subprocess.PIPE, check=True).stdout


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("--out", type=Path, required=True)
    args.add_argument("--serial", type=int, default=int(time.time()), help="must grow with each index (default: the time)")
    args.add_argument("--root", type=Path, default=ROOT, help="where modules/ and blocked.toml are")
    args.add_argument("--public-key", type=Path, help="also write the public key there, as Nous holds it")
    a = args.parse_args()
    key = os.environ.pop("NOUS_STORE_KEY", "")
    if "PRIVATE KEY" not in key:
        sys.exit("NOUS_STORE_KEY must hold the signing key")

    modules, bad = read_all(a.root / "modules")
    if bad:
        sys.exit("\n".join(f"{name}: {why}" for name, why in bad))
    index = json.dumps(
        {
            "format": 1,
            "serial": a.serial,
            "modules": [{"id": m["id"], **m["store"], "manifest": m["text"], "sample": m["sample"]} for m in modules],
            "blocked": read_blocked(a.root / "blocked.toml"),
        },
        ensure_ascii=False,
    )
    message = PURPOSE + index.encode("utf-8")
    with tempfile.TemporaryDirectory() as private:  # (0700, and gone after)
        file = Path(private) / "key.pem"
        file.touch(mode=0o600)
        file.write_text(key.strip() + "\n")
        signature = openssl("dgst", "-sha256", "-sign", str(file), data=message)
        public = openssl("ec", "-pubout", "-outform", "DER", data=key.encode())
        # Checked again as anyone would, with only the public half.
        (Path(private) / "sig").write_bytes(signature)
        (Path(private) / "pub.pem").write_bytes(openssl("ec", "-pubout", data=key.encode()))
        openssl("dgst", "-sha256", "-verify", f"{private}/pub.pem", "-signature", f"{private}/sig", data=message)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps({"signature": base64.b64encode(signature).decode(), "index": index}, ensure_ascii=False), encoding="utf-8")
    if a.public_key:
        # The point itself: the last 65 bytes of the DER.
        a.public_key.write_text(base64.b64encode(public[-65:]).decode() + "\n")
    print(f"{a.out}: {len(modules)} modules, serial {a.serial}, {a.out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
