from pathlib import Path
from base64 import b64decode
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
import os, sys, subprocess, tempfile, urllib.request, re, time

folder = Path(__file__).resolve().parent
version = (folder / "VERSION").read_text().strip()
url = "https://github.com/JasonSX1/stremio-filters/releases/latest/download/"


def fetch(name, limit):
    with urllib.request.urlopen(
        urllib.request.Request(
            url + name, headers={"User-Agent": "StremioFilters/" + version}
        ),
        timeout=15,
    ) as response:
        data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError("Oversized update")
        return data


def verify(v, data, sig):
    key = Ed25519PublicKey.from_public_bytes((folder / "public.key").read_bytes())
    key.verify(b64decode(sig, validate=True), v.encode() + b"\n" + data)


def check():
    if not getattr(sys, "frozen", False):
        return
    directory = Path(sys.executable).parent
    if (directory / "disable-updates.txt").exists():
        return
    stamp = directory / "last-check"
    if stamp.exists() and time.time() - stamp.stat().st_mtime < 86400:
        return
    v, sig = fetch("release.txt", 512).decode().splitlines()
    if not re.fullmatch(r"\d+\.\d+\.\d+", v):
        return
    if tuple(map(int, v.split("."))) <= tuple(map(int, version.split("."))):
        stamp.touch()
        return
    data = fetch("StremioFilters-Setup.exe", 64000000)
    verify(v, data, sig)
    return v, sig, data


def install(result):
    v, sig, data = result
    with tempfile.NamedTemporaryFile(
        dir=Path(sys.executable).parent, suffix=".exe", prefix="update-", delete=False
    ) as f:
        f.write(data)
    verify(v, Path(f.name).read_bytes(), sig)
    subprocess.Popen(
        [f.name, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-", "/UPDATE"],
        cwd=str(Path(f.name).parent),
    )
