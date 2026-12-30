from pathlib import Path
import os, sys, subprocess
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from base64 import b64encode, b64decode

keyfile = Path(os.environ["LOCALAPPDATA"]) / "StremioFiltersSigning" / "release.dpapi"
keyfile.parent.mkdir(exist_ok=True)


def protect(data, action):
    command = (
        "Add-Type -AssemblyName System.Security; $b=[Convert]::FromBase64String([Console]::ReadLine()); [Convert]::ToBase64String([Security.Cryptography.ProtectedData]::"
        + action
        + "($b,$null,'CurrentUser'))"
    )
    return b64decode(
        subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", command],
            input=b64encode(data) + b"\n",
        )
    )


if sys.argv[1] == "init":
    if keyfile.exists() or Path("public.key").exists():
        raise SystemExit("Existing key")
    key = Ed25519PrivateKey.generate()
    keyfile.write_bytes(protect(key.private_bytes_raw(), "Protect"))
    Path("public.key").write_bytes(key.public_key().public_bytes_raw())
else:
    key = Ed25519PrivateKey.from_private_bytes(
        protect(keyfile.read_bytes(), "Unprotect")
    )
    if key.public_key().public_bytes_raw() != Path("public.key").read_bytes():
        raise SystemExit("Wrong key")
    version = Path("VERSION").read_text().strip()
    data = Path("dist/StremioFilters-Setup.exe").read_bytes()
    Path("dist/release.txt").write_text(
        version + "\n" + b64encode(key.sign(version.encode() + b"\n" + data)).decode()
    )
