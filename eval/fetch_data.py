"""Download the 10 test images, pinned to one commit and checked by git hash."""

import hashlib
import urllib.request
from pathlib import Path

COMMIT = "cf2e65097d68d5afdda120829c64b65f39747c7c"
URL = (
    "https://raw.githubusercontent.com/FrancisCrickInstitute/"
    "introduction-to-image-analysis/{commit}/Data/idr0028/{name}"
)
DATA_DIR = Path(__file__).resolve().parent / "data" / "idr0028"
BLOBS = {
    "003003-10.tif": "47571b264eb453bcc75600c5b375ebc34182c1f7",
    "003003-11.tif": "a791f976d0b7954736ff4edc029b1e9518cedb0a",
    "003003-12.tif": "a0fc634e2984c5172592b739ef701c87a5becfe0",
    "003003-13.tif": "976d8280127dde7bab1e48d7495f375835a423c6",
    "003003-14.tif": "e1b6f663011c324a182c8f60e7f1f894c9c65707",
    "003003-15.tif": "b48aef883c66680668cbe7d970d2ef9f511702f2",
    "003003-16.tif": "4d95e038de93b7490ca9aac11cab5f21bddae74e",
    "003003-17.tif": "5acd6c818114f56bd051d9062cce158f5c6e5ee9",
    "003003-18.tif": "b2e53b1505262952eb09968789a9b30f2ef3cb9d",
    "003003-19.tif": "5579b31537a0b488e4c2a894cf0f2b27ed9d12d4",
}


def git_blob_hash(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for name, expected in BLOBS.items():
        path = DATA_DIR / name
        if path.exists() and git_blob_hash(path.read_bytes()) == expected:
            continue
        with urllib.request.urlopen(
            URL.format(commit=COMMIT, name=name), timeout=60
        ) as response:
            data = response.read()
        if git_blob_hash(data) != expected:
            raise SystemExit(f"{name}: downloaded file does not match the expected hash")
        path.write_bytes(data)
        print(f"downloaded {name}")
    print(f"{len(BLOBS)} images ready in {DATA_DIR}")


if __name__ == "__main__":
    main()
