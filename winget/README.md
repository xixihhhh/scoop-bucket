# WinGet manifest templates

These are versioned multi-file templates for review. New submissions use [manifest schema 1.28.0](https://github.com/microsoft/winget-pkgs/tree/master/doc/manifest/schema/1.28.0). Historical directories retain the schema originally used. No submission to, or acceptance by, [microsoft/winget-pkgs](https://github.com/microsoft/winget-pkgs) is implied.

新版本使用 1.28.0 模式，历史版本的四份清单保持原样。模板通过结构检查后，还应在 Windows 上验证安装、升级、卸载与签名状态。当前可用的 Windows 分发入口是 [Scoop](../README.md)。

| Package | Version directory | Installer |
| --- | --- | --- |
| xixihhhh.ClipForge | [0.15.0](manifests/x/xixihhhh/ClipForge/0.15.0/) | `ClipForge.Setup.0.15.0.exe` |
| xixihhhh.HotClip | [0.41.1](manifests/x/xixihhhh/HotClip/0.41.1/) | `HotClip-0.41.1-win-x64.exe` |

The latest templates use x64 NSIS installers. [HotClip 0.41.0](manifests/x/xixihhhh/HotClip/0.41.0/) remains available for teams comparing the earlier build. Use 0.41.1 when running the MCP package with npm installation scripts disabled. The HotClip Scoop entry uses a different archive. Copy the EXE digest from the tagged release when preparing a new WinGet directory. Keep existing versions for review.

## Validation

On Windows, run [winget validate](https://learn.microsoft.com/en-us/windows/package-manager/winget/validate) from this directory with the Windows Package Manager installed.

```powershell
winget validate --manifest .\manifests\x\xixihhhh\ClipForge\0.15.0
winget validate --manifest .\manifests\x\xixihhhh\HotClip\0.41.1
```

The [repository checks](../scripts/check_windows.py) validate the four documents per version against the Microsoft schemas and compare installer URLs and SHA-256 values with the GitHub release API. They do not run or install the applications. Check Microsoft's current contribution requirements separately before proposing any submission.
