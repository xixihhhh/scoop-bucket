# xixihhhh Studio · Scoop bucket

[Studio](https://xixihhhh.github.io/) · [中文目录](https://xixihhhh.github.io/zh.html) · [Homebrew for macOS and Linux](https://github.com/xixihhhh/homebrew-tap) · [WinGet templates](winget/README.md)

[Try HotClip review in the browser](https://xixihhhh.github.io/hotclip/review-challenge.html) or [watch the ClipForge coffee ad](https://xixihhhh.github.io/clipforge/videos/demo-coffee-film.mp4) without installing anything. A clean Windows 11 first launch has yet to be verified for both desktop apps.

Install [Scoop](https://scoop.sh/) first. Add this bucket once in PowerShell, then choose the packages you need.

```powershell
scoop bucket add xixihhhh https://github.com/xixihhhh/scoop-bucket
scoop install xixihhhh/muxgate
scoop install xixihhhh/clipforge
scoop install xixihhhh/hotclip
scoop install xixihhhh/dubforge
scoop install xixihhhh/orbitreel
```

## Packages · 安装包

| Manifest | Release | Windows build |
| --- | --- | --- |
| [muxgate](bucket/muxgate.json) | [0.7.3](https://github.com/xixihhhh/muxgate/releases/tag/v0.7.3) | CLI ZIP · x64 and ARM64 |
| [clipforge](bucket/clipforge.json) | [0.20.2](https://github.com/xixihhhh/clipforge/releases/tag/v0.20.2) | Scoop extracts `ClipForge.Setup.0.20.2.exe` · x64 |
| [hotclip](bucket/hotclip.json) | [0.44.0](https://github.com/xixihhhh/hotclip/releases/tag/v0.44.0) | Portable ZIP `HotClip-0.44.0-win-x64.zip` · x64 |
| [dubforge](bucket/dubforge.json) | [0.2.0](https://github.com/xixihhhh/dubforge/releases/tag/v0.2.0) | Zero-dep Node CLI, loopback `dubforge studio` & MCP tarball `dubforge-0.2.0.tgz` (requires Node.js + FFmpeg) |
| [orbitreel](bucket/orbitreel.json) | [0.2.0](https://github.com/xixihhhh/orbitreel/releases/tag/v0.2.0) | Zero-dep Node CLI, Audio Beat-Sync 3D & loopback `orbitreel studio` tarball `orbitreel-0.2.0.tgz` (requires Node.js + FFmpeg) |

For a local mock request, start `muxgate serve --mode dry-run`. Configuring live providers can send data to an external service and incur fees.

先用模拟模式验证请求和缓存，再接入真实服务。Scoop 的 HotClip 使用便携 ZIP，WinGet 模板引用安装版 EXE。两个文件的 SHA-256 不同，核对时请看清文件名和架构。

## Verify a manual download · 手动核验

The manifests pin SHA-256 values for the original release files. ClipForge's `#/dl.7z` is a local extraction hint. Compare the digest of the original EXE. In the download folder, run the commands for your file.

```powershell
Get-FileHash .\muxgate_0.7.3_windows_amd64.zip -Algorithm SHA256
Get-FileHash .\muxgate_0.7.3_windows_arm64.zip -Algorithm SHA256
Get-FileHash .\ClipForge.Setup.0.20.2.exe -Algorithm SHA256
Get-FileHash .\HotClip-0.44.0-win-x64.zip -Algorithm SHA256
Get-FileHash .\HotClip-0.44.0-win-x64.exe -Algorithm SHA256
Get-FileHash .\dubforge-0.2.0.tgz -Algorithm SHA256
Get-FileHash .\orbitreel-0.2.0.tgz -Algorithm SHA256
Get-AuthenticodeSignature .\ClipForge.Setup.0.20.2.exe
Get-AuthenticodeSignature .\HotClip-0.44.0-win-x64.exe
```

[ClipForge](https://github.com/xixihhhh/clipforge/blob/v0.20.2/.github/workflows/release.yml) and [HotClip](https://github.com/xixihhhh/hotclip/blob/v0.44.0/README.md) describe their Windows builds as unsigned. [File hashes](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/get-filehash) establish byte consistency with a trusted reference. [Authenticode](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-authenticodesignature) reports the signature status of a supported file.

两款桌面应用的 Windows 构建未提供已验证的发行者签名。如果摘要不一致，停止安装。遇到 SmartScreen 警告，请停止安装并核对来源和签名。请勿把摘要一致当作安全保证。

## Maintenance · 维护

```powershell
scoop update
scoop update muxgate hotclip clipforge dubforge orbitreel
```

To remove an installed package, for example MuxGate, run `scoop uninstall muxgate`.

The [sync workflow](.github/workflows/sync-releases.yml) follows upstream releases for [Scoop manifests](scripts/sync_manifests.py). The [checks](.github/workflows/ci.yml) validate manifest fields, compare hashes with published GitHub assets and check the Windows templates against their Microsoft schemas. The versioned WinGet files are maintained separately. They do not indicate acceptance by Microsoft's repository.

The bucket definitions and scripts are [MIT licensed](LICENSE). MuxGate, DubForge and OrbitReel use MIT. ClipForge and HotClip use AGPL-3.0-only.
