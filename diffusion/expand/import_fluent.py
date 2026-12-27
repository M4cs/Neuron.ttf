"""Read two pinned static data files from a local Iconify package archive."""

from pathlib import Path
from argparse import ArgumentParser
from hashlib import sha256
import json
import tarfile

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "atlas" / "data" / "iconify-json-fluent-emoji-flat-1.2.6.tgz"
FINGERPRINT = "7d064769dee690815f823bc5bcc511d957198caf9f5edd8dd9c1aa48a6aeb175"


def main(archive):
    if sha256(archive.read_bytes()).hexdigest() != FINGERPRINT:
        raise ValueError("Expected the pinned @iconify-json/fluent-emoji-flat 1.2.6 archive")
    with tarfile.open(archive, "r:gz") as f:
        icons = json.load(f.extractfile("package/icons.json"))
        groups = json.load(f.extractfile("package/metadata.json"))["categories"]
    output = {}
    for row in (HERE / "data" / "fluent-selection.txt").read_text(encoding="utf-8").splitlines():
        if not row or row.startswith("#"):
            continue
        name = row.split("|")[0].split(":")[0]
        assert name not in output
        obj = icons["icons"][name]
        group = next(category for category, items in groups.items() if name in items)
        output[name] = dict(
            body=obj["body"],
            category=group,
            width=obj.get("width", icons.get("width", icons.get("height", 16))),
            height=obj.get("height", icons.get("height", 16)),
        )
    assert len(output) == 182
    (HERE / "data" / "fluent-extra.json").write_bytes(
        json.dumps(output, separators=(",", ":"), sort_keys=True).encode()
    )
    print("Imported", len(output), "selected Microsoft Fluent flat illustrations")


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("archive", type=Path, nargs="?", default=ARCHIVE)
    main(p.parse_args().archive)
