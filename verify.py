from pathlib import Path
from cryptography.exceptions import InvalidSignature
import updates
data=Path("dist/StremioFilters-Setup.exe").read_bytes()
version,sig=Path("dist/release.txt").read_text().splitlines()
assert version==updates.version
updates.verify(version,data,sig)
for v,b in [(version,data+b"!"),("999.0.0",data)]:
    try:
        updates.verify(v,b,sig)
    except InvalidSignature:
        continue
    raise AssertionError("Invalid release accepted")
print("Release verification passed")
