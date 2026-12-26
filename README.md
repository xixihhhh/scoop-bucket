# Scoop Bucket for xixihhhh Studio (`xixihhhh/scoop-bucket`)

Official [Scoop](https://scoop.sh) bucket (plus ready-to-submit [WinGet](./winget/) manifests) for Windows CLI tools and desktop apps by [xixihhhh](https://github.com/xixihhhh) ([Studio Hub](https://xixihhhh.github.io/)).

[xixihhhh 开源工具矩阵](https://xixihhhh.github.io/zh.html)的官方 Windows Scoop 仓库（附即用 WinGet 清单模板）。

---

## Available Apps / 包含应用

| Manifest | Application | Packaging | Version | License |
| :--- | :--- | :--- | :--- | :--- |
| `muxgate` | **[MuxGate](https://github.com/xixihhhh/muxgate)** | Single-binary CLI ZIP (`windows_amd64.zip` + `windows_arm64.zip`) | `0.3.0` | MIT |
| `hotclip` | **[HotClip](https://github.com/xixihhhh/hotclip)** | Official Portable ZIP (`HotClip-0.39.0-win-x64.zip`) | `0.39.0` | AGPL-3.0 |
| `clipforge` | **[ClipForge](https://github.com/xixihhhh/clipforge)** | Extracted Electron NSIS (`ClipForge.Setup.0.13.2.exe`) | `0.13.2` | AGPL-3.0 |

> Looking for **[Dramake](https://github.com/xixihhhh/ai-short-drama-skill)** (AI short-drama director skill)? Install it via `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` (or `--skill dramake` for Chinese).
> macOS & Linux users can install MuxGate, MCPTape, UIProof, CutBridge, ClipForge, and HotClip via **[xixihhhh/homebrew-tap](https://github.com/xixihhhh/homebrew-tap)**.

---

## Quick Install / 快速安装

```powershell
# Add the bucket / 添加仓库
scoop bucket add xixihhhh https://github.com/xixihhhh/scoop-bucket

# Install MuxGate CLI and/or Desktop Apps / 安装命令行工具或桌面应用
scoop install xixihhhh/muxgate
scoop install xixihhhh/hotclip
scoop install xixihhhh/clipforge
```

### Upgrade / 升级

```powershell
scoop update
scoop update muxgate hotclip clipforge
```

### Uninstall / 卸载

```powershell
scoop uninstall muxgate hotclip clipforge
```

---

## Windows SmartScreen Note / 首次启动提示

Desktop applications (`HotClip` & `ClipForge`) are open-source community builds and do not yet use a commercial EV Authenticode certificate (SignPath Foundation application in progress). If Windows Defender SmartScreen shows a warning on first launch, click **"More info" → "Run anyway"**.

两款桌面端均为开源自构建版本，尚未签名（正在申请 SignPath 免费开源代码签名）。如首次启动弹出 Windows SmartScreen 提示，点击「更多信息」→「仍要运行」即可。

---

## WinGet Manifests / WinGet 提交模板

Ready-to-submit `microsoft/winget-pkgs` v1.6.0 manifests and submission instructions are included under [`winget/`](./winget/README.md).

---

## Automatic Release Sync / 自动版本同步

This bucket runs [`.github/workflows/sync-releases.yml`](./.github/workflows/sync-releases.yml) daily (and via manual dispatch) using [`scripts/sync_manifests.py`](./scripts/sync_manifests.py) to read the latest GitHub Release versions and official SHA256 digests from `xixihhhh/muxgate`, `xixihhhh/clipforge`, and `xixihhhh/hotclip`, validate JSON schemas, and commit updates automatically.

## License

Bucket manifests and sync scripts in this repository are licensed under the [MIT License](./LICENSE). Each installed application remains governed by its own upstream license (MIT for MuxGate; AGPL-3.0 for ClipForge and HotClip).
