# WinGet Manifest Templates (`microsoft/winget-pkgs`)

Ready-to-submit WinGet 1.6.0 multi-file manifests for **ClipForge** (`xixihhhh.ClipForge`) and **HotClip** (`xixihhhh.HotClip`).

本目录包含可直接提交至官方 [`microsoft/winget-pkgs`](https://github.com/microsoft/winget-pkgs) 的 WinGet 1.6.0 清单模板。

## Included Manifests / 包含清单

- `manifests/x/xixihhhh/ClipForge/0.13.1/` — NSIS Setup (`ClipForge.Setup.0.13.1.exe`)
- `manifests/x/xixihhhh/HotClip/0.38.1/` — NSIS Setup (`HotClip-0.38.1-win-x64.exe`)

> Note: Scoop uses HotClip's portable `.zip` (`HotClip-0.38.1-win-x64.zip`), whereas WinGet uses the NSIS `.exe` installer (`HotClip-0.38.1-win-x64.exe`) so Windows Apps & Features registration and silent upgrades work natively.

## One-Step Submission Workflow / 一键提交流程

### Option A: Automated submission with Komac (Recommended, macOS/Linux/Windows)

[Komac](https://github.com/russellbanks/Komac) validates manifests, forks `microsoft/winget-pkgs`, and opens the PR automatically:

```bash
# Install komac (macOS)
brew install komac

# Submit ClipForge
komac new xixihhhh.ClipForge \
  --version 0.13.1 \
  --urls https://github.com/xixihhhh/clipforge/releases/download/v0.13.1/ClipForge.Setup.0.13.1.exe \
  --submit

# Submit HotClip
komac new xixihhhh.HotClip \
  --version 0.38.1 \
  --urls https://github.com/xixihhhh/hotclip/releases/download/v0.38.1/HotClip-0.38.1-win-x64.exe \
  --submit
```

### Option B: Manual PR using these exact manifests (Windows)

1. Fork and clone `https://github.com/microsoft/winget-pkgs`.
2. Copy the `manifests/x/xixihhhh/...` folders from this directory into your fork's `manifests/` tree.
3. Validate locally on Windows with `winget`:
   ```powershell
   winget validate --manifest manifests\x\xixihhhh\ClipForge\0.13.1
   winget validate --manifest manifests\x\xixihhhh\HotClip\0.38.1
   ```
4. Test local installation on Windows:
   ```powershell
   winget settings --enable LocalManifestFiles
   winget install --manifest manifests\x\xixihhhh\ClipForge\0.13.1
   winget install --manifest manifests\x\xixihhhh\HotClip\0.38.1
   ```
5. Open a PR to `microsoft/winget-pkgs` titled `New package: xixihhhh.ClipForge version 0.13.1` (and a separate PR for `xixihhhh.HotClip`).

## Automated Subsequent Updates / 后续发版自动提 PR

Once the initial PR is merged into `microsoft/winget-pkgs`, you can add [`vedantmgoyal9/winget-releaser`](https://github.com/vedantmgoyal9/winget-releaser) to your release workflow or run `komac update <PackageIdentifier> --version <ver> --submit` on each release.
