#!/usr/bin/env python3
"""Read-only checks for Scoop packages and versioned WinGet templates."""
import json
import os
import re
import subprocess
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_VERSION = "1.28.0"
HISTORICAL = {"ClipForge": {"0.13.1", "0.13.3"}, "HotClip": {"0.38.1", "0.39.1"}}
DOCUMENTS = {"installer": ".installer", "defaultLocale": ".locale.en-US", "locale": ".locale.zh-CN", "version": ""}


@lru_cache(maxsize=None)
def github(path):
    return json.loads(subprocess.check_output(["gh", "api", path], text=True))


@lru_cache(maxsize=None)
def schema(kind, version):
    cached = os.environ.get("WINGET_SCHEMA_DIR")
    if cached:
        path = Path(cached) / version / f"{kind}.json"
        if not path.exists():
            path = Path(cached) / f"{kind}.json"
        value = json.loads(path.read_text())
        if value["$id"].lower() != f"https://aka.ms/winget-manifest.{kind.lower()}.{version}.schema.json":
            raise ValueError(f"Incorrect cached Microsoft schema for {kind} {version}")
        return value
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
    if release["draft"] or release["prerelease"] or release["tag_name"] != f"v{version}":
        raise ValueError(f"Expected a public stable release for {name} {version}")
    match = next((a for a in release["assets"] if a["browser_download_url"] == url), None)
    if not match or match.get("digest") != "sha256:" + digest.lower():
        raise ValueError(f"Release digest mismatch for {url}")
    print("Verified", urlsplit(url).path)


for filename in sorted((ROOT / "bucket").glob("*.json")):
    data = json.loads(filename.read_text())
    for arch in data["architecture"].values():
        verify(arch["url"], arch["hash"], filename.stem, data["version"])

manifests = ROOT / "winget/manifests/x/xixihhhh"
for package in HISTORICAL:
    if not any(p.is_dir() and p.name not in HISTORICAL[package] for p in (manifests / package).iterdir()):
        raise ValueError(f"Missing current WinGet template for {package}")
for folder in sorted(manifests.glob("*/*")):
    if not folder.is_dir():
        continue
    product, version = folder.parent.name, folder.name
    if product not in HISTORICAL or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError(f"Unexpected WinGet package directory: {folder}")
    historical = version in HISTORICAL[product]
    kinds = set()
    for filename in sorted(folder.glob("*.yaml")):
        text = filename.read_text()
        doc = yaml.safe_load(text)
        kind = doc["ManifestType"]
        if kind not in DOCUMENTS or filename.name != f"xixihhhh.{product}{DOCUMENTS[kind]}.yaml":
            raise ValueError(f"Unexpected WinGet manifest name or type in {filename}")
        if not historical:
            header = f"# yaml-language-server: $schema=https://aka.ms/winget-manifest.{kind.lower()}.{SCHEMA_VERSION}.schema.json"
            if doc["ManifestVersion"] != SCHEMA_VERSION or header not in text.splitlines():
                raise ValueError(f"Expected WinGet {SCHEMA_VERSION} schema and header in {filename}")
            if kind == "installer" and (doc["InstallerType"] != "nullsoft" or doc["Scope"] != "user"
                                        or len(doc["Installers"]) != 1):
                raise ValueError(f"Expected a single user-scope NSIS installer in {filename}")
            if kind == "version" and doc["DefaultLocale"] != "en-US":
                raise ValueError(f"Wrong default locale in {filename}")
            if kind in {"defaultLocale", "locale"}:
                locale = "en-US" if kind == "defaultLocale" else "zh-CN"
                if doc["PackageLocale"] != locale:
                    raise ValueError(f"Wrong locale in {filename}")
        kinds.add(kind)
        jsonschema.validate(doc, schema(kind, doc["ManifestVersion"]), format_checker=jsonschema.FormatChecker())
        if doc["PackageVersion"] != folder.name or doc["PackageIdentifier"] != "xixihhhh." + folder.parent.name:
            raise ValueError(f"Wrong version or identifier in {filename}")
        for installer in doc.get("Installers", []):
            exe = f"ClipForge.Setup.{version}.exe" if product == "ClipForge" else f"HotClip-{version}-win-x64.exe"
            if installer["Architecture"] != "x64" or not installer["InstallerUrl"].endswith("/" + exe):
                raise ValueError(f"Expected an x64 NSIS installer in {filename}")
            verify(installer["InstallerUrl"], installer["InstallerSha256"], folder.parent.name.lower(), folder.name)
    if kinds != set(DOCUMENTS):
        raise ValueError(f"Incomplete Windows manifests in {folder}")
