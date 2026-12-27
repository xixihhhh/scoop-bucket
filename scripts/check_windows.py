#!/usr/bin/env python3
"""Read-only checks for Scoop packages and versioned WinGet templates."""
import json
import os
import subprocess
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]


@lru_cache(maxsize=None)
def github(path):
    return json.loads(subprocess.check_output(["gh", "api", path], text=True))


@lru_cache(maxsize=None)
def schema(kind, version):
    cached = os.environ.get("WINGET_SCHEMA_DIR")
    if cached:
        return json.loads((Path(cached) / f"{kind}.json").read_text())
    uri = f"repos/microsoft/winget-cli/contents/schemas/JSON/manifests/v{version}/manifest.{kind}.{version}.json"
    return json.loads(subprocess.check_output(
        ["gh", "api", "-H", "Accept: application/vnd.github.raw+json", uri], text=True
    ))


def verify(url, digest, name, version):
    url = url.split("#", 1)[0]
    expected = f"https://github.com/xixihhhh/{name}/releases/download/v{version}/"
    if not url.startswith(expected):
        raise ValueError(f"Wrong origin, repository or tag for {name}")
    release = github(f"repos/xixihhhh/{name}/releases/tags/v{version}")
    match = next((a for a in release["assets"] if a["browser_download_url"] == url), None)
    if not match or match.get("digest") != "sha256:" + digest.lower():
        raise ValueError(f"Release digest mismatch for {url}")
    print("Verified", urlsplit(url).path)


for filename in sorted((ROOT / "bucket").glob("*.json")):
    data = json.loads(filename.read_text())
    for arch in data["architecture"].values():
        verify(arch["url"], arch["hash"], filename.stem, data["version"])

manifests = ROOT / "winget/manifests/x/xixihhhh"
for folder in sorted(manifests.glob("*/*")):
    if not folder.is_dir():
        continue
    kinds = set()
    for filename in sorted(folder.glob("*.yaml")):
        doc = yaml.safe_load(filename.read_text())
        kind = doc["ManifestType"]
        kinds.add(kind)
        jsonschema.validate(doc, schema(kind, doc["ManifestVersion"]))
        if doc["PackageVersion"] != folder.name or doc["PackageIdentifier"] != "xixihhhh." + folder.parent.name:
            raise ValueError(f"Wrong version or identifier in {filename}")
        for installer in doc.get("Installers", []):
            verify(installer["InstallerUrl"], installer["InstallerSha256"], folder.parent.name.lower(), folder.name)
    if kinds != {"installer", "defaultLocale", "locale", "version"}:
        raise ValueError(f"Incomplete Windows manifests in {folder}")
