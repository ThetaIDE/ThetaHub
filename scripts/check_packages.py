#!/usr/bin/env python3
"""Run Theta's installer checks on the current release of each given registry entry, without installing.

Usage: check_packages.py --ide THETA_IDE_CHECKOUT REGISTRY_JSON...

Each entry's current archive is read from packages/ or downloaded, verified against its SHA-256, and
checked with `python -m src.app.components check ARCHIVE` from the Theta-IDE checkout: manifest and
payload, SDK-only imports, and imports the package does not declare. Exits 1 when any check fails.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from validate_manifest import release_archive


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ide", type=Path, required=True, help="A Theta-IDE checkout")
    parser.add_argument("manifests", nargs="*", type=Path)
    args = parser.parse_args()
    failed = 0
    for path in args.manifests:
        if not path.is_file():  # a removed entry has nothing to check
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        release = data["releases"][data["version"]]
        content = release_archive(release)
        if hashlib.sha256(content).hexdigest() != release["sha256"]:
            print(f"FAIL {path}: archive SHA-256 does not match the release entry")
            failed += 1
            continue
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / f"{data['id']}-{data['version']}.zip"
            archive.write_bytes(content)
            result = subprocess.run([sys.executable, "-m", "src.app.components", "check", str(archive)],
                                    cwd=args.ide, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"PASS {data['id']} {data['version']}")
            continue
        failed += 1
        print(f"FAIL {data['id']} {data['version']}")
        try:
            report = json.loads(result.stdout)
            for problem in report.get("problems", []):
                print(f"   - {problem}")
        except json.JSONDecodeError:
            print((result.stdout + result.stderr).strip())
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
