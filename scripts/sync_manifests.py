#!/usr/bin/env python3
"""Sync Scoop bucket manifests with latest GitHub Releases.

Zero third-party dependencies. Reads SHA256SUMS.txt (when configured) or GitHub Release
asset `digest` (sha256:...) first, with streaming download fallback when unavailable.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
BUCKET_DIR = ROOT / "bucket"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

TARGETS: List[Dict[str, Any]] = [
    {
        "manifest": "hotclip",
        "repo": "xixihhhh/hotclip",
        "architectures": {
            "64bit": {
                "asset_template": "HotClip-{version}-win-x64.zip",
                "url_suffix": "",
            },
        },
    },
    {
        "manifest": "clipforge",
        "repo": "xixihhhh/clipforge",
        "architectures": {
            "64bit": {
                "asset_template": "ClipForge.Setup.{version}.exe",
                "url_suffix": "#/dl.7z",
            },
        },
    },
    {
        "manifest": "muxgate",
        "repo": "xixihhhh/muxgate",
        "checksums_asset": "SHA256SUMS.txt",
        "architectures": {
            "64bit": {
                "asset_template": "muxgate_{version}_windows_amd64.zip",
                "url_suffix": "",
            },
            "arm64": {
                "asset_template": "muxgate_{version}_windows_arm64.zip",
                "url_suffix": "",
                "optional": True,
            },
        },
    },
    {
        "manifest": "dubforge",
        "repo": "xixihhhh/dubforge",
        "checksums_asset": "SHA256SUMS.txt",
        "architectures": {
            "64bit": {
                "asset_template": "dubforge-{version}.tgz",
                "url_suffix": "",
            },
        },
    },
    {
        "manifest": "orbitreel",
        "repo": "xixihhhh/orbitreel",
        "checksums_asset": "SHA256SUMS.txt",
        "architectures": {
            "64bit": {
                "asset_template": "orbitreel-{version}.tgz",
                "url_suffix": "",
            },
        },
    },
]


def github_headers() -> Dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "xixihhhh-scoop-bucket-sync/1.0",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token.strip()}"
    return headers


def fetch_latest_release(repo: str) -> Dict:
    url = f"https://api.github.com/repos/{repo}/releases/latest"
    req = urllib.request.Request(url, headers=github_headers())
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                release = json.load(resp)
            break
        except urllib.error.URLError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)
    tag = release.get("tag_name", "")
    if release.get("draft") or release.get("prerelease") or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError(f"Expected a stable vX.Y.Z release for {repo}")
    for asset in release["assets"]:
        expected = f"https://github.com/{repo}/releases/download/{tag}/{asset['name']}"
        if asset.get("browser_download_url") != expected or asset.get("state") != "uploaded":
            raise ValueError(f"Unexpected release asset for {repo} {tag}")
    return release


def fetch_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "xixihhhh-scoop-bucket-sync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def parse_checksums(text: str) -> Dict[str, str]:
    result: Dict[str, str] = {}
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) >= 2:
            digest = parts[0].strip().lower()
            filename = parts[-1].lstrip("*")
            if SHA256_RE.match(digest):
                result[filename] = digest
    return result


def compute_remote_sha256(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "xixihhhh-scoop-bucket-sync/1.0"})
    digest = hashlib.sha256()
    with urllib.request.urlopen(req, timeout=300) as resp:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def extract_sha256(asset: Dict, checksums: Dict[str, str], allow_download: bool) -> str:
    name = asset.get("name") or ""
    if name in checksums:
        if asset.get("digest") and asset["digest"] != "sha256:" + checksums[name]:
            raise ValueError(f"Release checksum disagrees with the GitHub digest for {name}")
        return checksums[name]

    raw_digest = asset.get("digest") or ""
    if isinstance(raw_digest, str) and raw_digest.startswith("sha256:"):
        candidate = raw_digest.split(":", 1)[1].strip().lower()
        if SHA256_RE.match(candidate):
            return candidate

    if allow_download:
        download_url = asset.get("browser_download_url")
        if download_url:
            print(f"  [fallback] computing sha256 by streaming {name}...", file=sys.stderr)
            return compute_remote_sha256(download_url)

    raise RuntimeError(
        f"Asset {name} has no valid sha256 digest in SHA256SUMS or GitHub API response"
    )


def update_manifest(
    path: Path,
    new_version: str,
    arch_updates: Dict[str, Tuple[str, str]],
    dry_run: bool,
) -> Tuple[bool, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    old_version = str(data.get("version", ""))
    arch_map = data.setdefault("architecture", {})

    changed = old_version != new_version
    for arch_key, (new_url, new_hash) in arch_updates.items():
        entry = arch_map.setdefault(arch_key, {})
        if entry.get("url", "") != new_url or str(entry.get("hash", "")).lower() != new_hash:
            changed = True
        entry["url"] = new_url
        entry["hash"] = new_hash

    if not changed:
        return False, old_version

    data["version"] = new_version
    if not dry_run:
        path.write_text(json.dumps(data, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")
    return True, old_version


def validate_all_manifests() -> None:
    required_keys = {"version", "description", "homepage", "license", "architecture", "bin", "checkver", "autoupdate"}
    for manifest_path in sorted(BUCKET_DIR.glob("*.json")):
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        missing = required_keys - set(data.keys())
        if missing:
            raise RuntimeError(f"{manifest_path.name} missing required fields: {sorted(missing)}")
        architecture = data["architecture"]
        if not isinstance(architecture, dict) or not isinstance(architecture.get("64bit"), dict):
            raise RuntimeError(f"{manifest_path.name} missing architecture.64bit")
        for arch_key, arch_cfg in architecture.items():
            if not isinstance(arch_cfg, dict):
                raise RuntimeError(f"{manifest_path.name} invalid architecture.{arch_key}")
            url = arch_cfg.get("url", "")
            digest = arch_cfg.get("hash", "")
            if not url.startswith("https://github.com/xixihhhh/"):
                raise RuntimeError(f"{manifest_path.name} unexpected {arch_key} url: {url}")
            if not SHA256_RE.match(digest):
                raise RuntimeError(f"{manifest_path.name} invalid {arch_key} sha256 hash: {digest}")


def write_github_output(updates: List[str]) -> None:
    output_path = os.environ.get("GITHUB_OUTPUT")
    if not output_path:
        return
    with open(output_path, "a", encoding="utf-8") as fh:
        fh.write(f"changed={'true' if updates else 'false'}\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync Scoop bucket manifests from GitHub Releases")
    parser.add_argument("--dry-run", action="store_true", help="Check releases without writing files")
    parser.add_argument(
        "--validate-only", action="store_true", help="Only validate local bucket/*.json files"
    )
    parser.add_argument(
        "--no-download-fallback",
        action="store_true",
        help="Fail instead of downloading the asset when GitHub API digest is missing",
    )
    args = parser.parse_args()

    if args.validate_only:
        validate_all_manifests()
        print("[ok] all bucket/*.json manifests passed schema and SHA256 validation")
        return 0

    updates: List[str] = []
    for target in TARGETS:
        manifest_name = target["manifest"]
        repo = target["repo"]
        manifest_path = BUCKET_DIR / f"{manifest_name}.json"
        if not manifest_path.exists():
            print(f"[error] missing manifest file: {manifest_path}", file=sys.stderr)
            return 1

        try:
            release = fetch_latest_release(repo)
        except urllib.error.URLError as exc:
            print(f"[error] failed to fetch latest release for {repo}: {exc}", file=sys.stderr)
            return 1

        tag = release["tag_name"]
        version = tag[1:]

        assets = release.get("assets") or []
        asset_by_name = {a.get("name"): a for a in assets if a.get("name")}

        checksums: Dict[str, str] = {}
        checksums_name = target.get("checksums_asset")
        if checksums_name and checksums_name in asset_by_name:
            cs_url = asset_by_name[checksums_name].get("browser_download_url")
            if cs_url:
                try:
                    checksums = parse_checksums(fetch_text(cs_url))
                except urllib.error.URLError as exc:
                    print(
                        f"[warn] failed to fetch {checksums_name} for {repo}: {exc}; falling back to asset digest",
                        file=sys.stderr,
                    )

        arch_updates: Dict[str, Tuple[str, str]] = {}
        missing_required = False
        for arch_key, arch_spec in target["architectures"].items():
            expected_name = arch_spec["asset_template"].format(version=version)
            asset: Optional[Dict] = asset_by_name.get(expected_name)
            if not asset:
                if arch_spec.get("optional"):
                    print(
                        f"[warn] {repo} {tag} missing optional {arch_key} asset {expected_name}; skipping arch",
                        file=sys.stderr,
                    )
                    continue
                print(
                    f"[warn] {repo} {tag} missing expected asset {expected_name}; skipping update",
                    file=sys.stderr,
                )
                missing_required = True
                break

            sha256 = extract_sha256(
                asset, checksums=checksums, allow_download=not args.no_download_fallback
            )
            download_url = (
                f"https://github.com/{repo}/releases/download/{tag}/{expected_name}"
                f"{arch_spec.get('url_suffix', '')}"
            )
            arch_updates[arch_key] = (download_url, sha256)

        if missing_required or "64bit" not in arch_updates:
            continue

        changed, old_ver = update_manifest(
            manifest_path, version, arch_updates, dry_run=args.dry_run
        )
        if changed:
            prefix = "[dry-run] would update" if args.dry_run else "[updated]"
            sha_preview = arch_updates["64bit"][1][:12]
            print(f"{prefix} {manifest_name}: {old_ver} -> {version} ({sha_preview}...)")
            updates.append(f"{manifest_name} {version}")
        else:
            print(f"[ok] {manifest_name} is already up to date ({version})")

    validate_all_manifests()
    write_github_output(updates)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
