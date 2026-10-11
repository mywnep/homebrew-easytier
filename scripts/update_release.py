"""Update the formula from the latest official stable release metadata."""

import json
import os
from pathlib import Path
import re
import subprocess


FORMULA = Path(__file__).resolve().parents[1] / "Formula/easytier.rb"


def update_formula(text, release):
    tag = release["tag_name"]
    if release["draft"] or release["prerelease"] or not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        raise ValueError("Expected a stable vX.Y.Z release")
    version = tag[1:]
    current = re.search(r'/releases/download/v(\d+\.\d+\.\d+)/', text).group(1)
    if tuple(map(int, version.split("."))) <= tuple(map(int, current.split("."))):
        return text

    assets = {asset["name"]: asset for asset in release["assets"]}
    for stanza, arch in (("arm", "aarch64"), ("intel", "x86_64")):
        name = f"easytier-macos-{arch}-{tag}.zip"
        asset = assets[name]
        if asset["state"] != "uploaded" or asset["size"] <= 0:
            raise ValueError(f"Asset is not ready: {name}")
        digest = asset.get("digest") or ""
        if not re.fullmatch(r"sha256:[a-f0-9]{64}", digest):
            raise ValueError(f"Missing or invalid GitHub SHA-256: {name}")
        pattern = rf'(?m)^(    {stanza}: +")[a-f0-9]{{64}}(",?)$'
        text, count = re.subn(pattern, lambda match: match[1] + digest[7:] + match[2], text)
        if count != 1:
            raise ValueError(f"Expected one {stanza} checksum")

    if text.count(f"/v{current}/") != 1 or text.count(f"-v{current}.zip") != 1:
        raise ValueError("Unexpected release URL layout")
    return text.replace(f"/v{current}/", f"/v{version}/").replace(f"-v{current}.zip", f"-v{version}.zip")


def main():
    release = json.loads(subprocess.check_output(
        ["gh", "api", "repos/EasyTier/EasyTier/releases/latest"], text=True
    ))
    original = FORMULA.read_text()
    updated = update_formula(original, release)
    changed = updated != original
    if changed:
        FORMULA.write_text(updated)
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a") as stream:
            stream.write(f"changed={str(changed).lower()}\n")
    print(f"Prepared {release['tag_name']}" if changed else "Already up to date")


if __name__ == "__main__":
    main()
