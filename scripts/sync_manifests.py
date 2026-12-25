#!/usr/bin/env python3
"""Sync Scoop bucket manifests (and optional WinGet manifest templates) with latest GitHub Releases.

Zero third-party dependencies. Reads GitHub Release asset `digest` (sha256:...) first,
with streaming download fallback when `digest` is unavailable.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent
BUCKET_DIR = ROOT / "bucket"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")

TARGETS = [
    {
        "manifest": "hotclip",
        "repo": "xixihhhh/hotclip",
        "asset_template": "HotClip-{version}-win-x64.zip",
        "url_suffix": "",
    },
    {
        "manifest": "clipforge",
        "repo": "xixihhhh/clipforge",
        "asset_template": "ClipForge.Setup.{version}.exe",
        "url_suffix": "#/dl.7z",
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
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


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


def extract_sha256(asset: Dict, allow_download: bool) -> str:
    raw_digest = asset.get("digest") or ""
    if isinstance(raw_digest, str) and raw_digest.startswith("sha256:"):
        candidate = raw_digest.split(":", 1)[1].strip().lower()
        if SHA256_RE.match(candidate):
            return candidate
    if allow_download:
        download_url = asset.get("browser_download_url")
        if download_url:
            print(f"  [fallback] computing sha256 by streaming {asset['name']}...", file=sys.stderr)
            return compute_remote_sha256(download_url)
    raise RuntimeError(
        f"Asset {asset.get('name')} has no valid sha256 digest in GitHub API response"
    )


def update_manifest(
    path: Path, new_version: str, new_url: str, new_hash: str, dry_run: bool
) -> Tuple[bool, str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    old_version = str(data.get("version", ""))
    arch64 = data.setdefault("architecture", {}).setdefault("64bit", {})
    old_url = arch64.get("url", "")
    old_hash = str(arch64.get("hash", "")).lower()

    if old_version == new_version and old_url == new_url and old_hash == new_hash:
        return False, old_version

    data["version"] = new_version
    arch64["url"] = new_url
    arch64["hash"] = new_hash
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
        arch64 = data["architecture"].get("64bit")
        if not isinstance(arch64, dict):
            raise RuntimeError(f"{manifest_path.name} missing architecture.64bit")
        url = arch64.get("url", "")
        digest = arch64.get("hash", "")
        if not url.startswith("https://github.com/xixihhhh/"):
            raise RuntimeError(f"{manifest_path.name} unexpected url: {url}")
        if not SHA256_RE.match(digest):
            raise RuntimeError(f"{manifest_path.name} invalid sha256 hash: {digest}")


def write_github_output(updates: List[str]) -> None:
    output_path = os.environ.get("GITHUB_OUTPUT")
    if not output_path:
        return
    with open(output_path, "a", encoding="utf-8") as fh:
        fh.write(f"changed={'true' if updates else 'false'}\n")
        fh.write(f"summary={', '.join(updates)}\n")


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

        tag = (release.get("tag_name") or "").strip()
        version = tag[1:] if tag.startswith("v") else tag
        if not version:
            print(f"[warn] skipping {repo}: empty tag_name", file=sys.stderr)
            continue

        expected_name = target["asset_template"].format(version=version)
        assets = release.get("assets") or []
        asset: Optional[Dict] = next((a for a in assets if a.get("name") == expected_name), None)
        if not asset:
            print(
                f"[warn] {repo} {tag} missing expected asset {expected_name}; skipping update",
                file=sys.stderr,
            )
            continue

        sha256 = extract_sha256(asset, allow_download=not args.no_download_fallback)
        download_url = f"https://github.com/{repo}/releases/download/{tag}/{expected_name}{target['url_suffix']}"
        changed, old_ver = update_manifest(
            manifest_path, version, download_url, sha256, dry_run=args.dry_run
        )
        if changed:
            prefix = "[dry-run] would update" if args.dry_run else "[updated]"
            print(f"{prefix} {manifest_name}: {old_ver} -> {version} ({sha256[:12]}...)")
            updates.append(f"{manifest_name} {version}")
        else:
            print(f"[ok] {manifest_name} is already up to date ({version})")

    validate_all_manifests()
    write_github_output(updates)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
