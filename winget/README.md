# WinGet manifest templates

These are versioned multi-file templates for review. They use manifest schema 1.6.0. No submission to, or acceptance by, [microsoft/winget-pkgs](https://github.com/microsoft/winget-pkgs) is implied.

本目录保存两套桌面应用的安装清单。模板通过结构检查后，还应在 Windows 上验证安装、升级、卸载与签名状态。当前可用的 Windows 分发入口是 [Scoop](../README.md)。

| Package | Version directory | Installer |
| --- | --- | --- |
| xixihhhh.ClipForge | [0.13.3](manifests/x/xixihhhh/ClipForge/0.13.3/) | `ClipForge.Setup.0.13.3.exe` |
| xixihhhh.HotClip | [0.39.1](manifests/x/xixihhhh/HotClip/0.39.1/) | `HotClip-0.39.1-win-x64.exe` |

Both templates use x64 NSIS installers. The HotClip Scoop entry uses a different archive. Copy the EXE digest from the tagged release when preparing a new WinGet directory. Keep existing versions for review.

## Validation

On Windows, run [winget validate](https://learn.microsoft.com/en-us/windows/package-manager/winget/validate) from this directory with the Windows Package Manager installed.

```powershell
winget validate --manifest .\manifests\x\xixihhhh\ClipForge\0.13.3
winget validate --manifest .\manifests\x\xixihhhh\HotClip\0.39.1
```

The [repository checks](../scripts/check_windows.py) validate the four documents per version against the Microsoft schemas and compare installer URLs and SHA-256 values with the GitHub release API. They do not run or install the applications. Check Microsoft's current contribution requirements separately before proposing any submission.
