#!/usr/bin/env python3
"""Run Theta's installer checks on the current release of each given registry entry, without installing.

Usage: check_packages.py --ide THETA_IDE_CHECKOUT REGISTRY_JSON...

Each entry's current archive is read from packages/ or downloaded, verified against its SHA-256, and
checked with `python -m src.app.components check ARCHIVE` from the Theta-IDE checkout: manifest and
payload, SDK-only imports, and imports the package does not declare. A settings preset's file is checked
with `python -m src.app.settings_presets check FILE` (`theta preset check`), which Theta runs before it
applies one. Exits 1 when any check fails.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from validate_manifest import is_preset_listing, preset_file, release_archive


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--ide", type=Path, required=True, help="A Theta-IDE checkout")
    parser.add_argument("manifests", nargs="*", type=Path)
    args = parser.parse_args()
    failed = 0
    for path in args.manifests:
        if path.suffix != ".json" or not path.is_file():  # a removed entry has nothing to check
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        release = data["releases"][data["version"]]
        preset = is_preset_listing(path)
        content = preset_file(release) if preset else release_archive(release)
        if hashlib.sha256(content).hexdigest() != release["sha256"].lower():
            print(f"FAIL {path}: {'preset file' if preset else 'archive'} SHA-256 does not match the release entry")
            failed += 1
            continue
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / f"{data['id']}-{data['version']}.{'toml' if preset else 'zip'}"
            target.write_bytes(content)
            checker = "src.app.settings_presets" if preset else "src.app.components"
            result = subprocess.run([sys.executable, "-m", checker, "check", str(target)],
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
