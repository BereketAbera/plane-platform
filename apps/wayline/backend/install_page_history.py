# Copyright (c) 2026 Bereket Abera
# SPDX-License-Identifier: AGPL-3.0-only
"""Install the audited page-history task only over the pinned upstream source."""
import argparse
import hashlib
from pathlib import Path

SOURCE_SHA256 = "401fbf96f9f58a622088ab8e1c2db74042e3c700b3d4bdefec6c4a6f788fc4c0"
RELATIVE_PATH = "plane/bgtasks/page_version_task.py"


def install(root, manifest, replacement):
    target = root / RELATIVE_PATH
    original = target.read_bytes()
    updated = replacement.read_bytes()
    if hashlib.sha256(original).hexdigest() != SOURCE_SHA256:
        raise SystemExit("Page-history source differs from the audited version; nothing changed")
    if b"# SPDX-License-Identifier: AGPL-3.0-only\n" not in updated:
        raise SystemExit("Page-history replacement must preserve its license header")
    compile(updated, RELATIVE_PATH, "exec", dont_inherit=True)
    entries = set(manifest.read_text().splitlines())
    entries.add(RELATIVE_PATH)
    target.write_bytes(updated)
    manifest.write_text("\n".join(sorted(entries)) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    install(args.root, args.manifest, Path(__file__).parent / "runtime/page_version_task.py")
