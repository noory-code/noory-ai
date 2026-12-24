---
name: flutter-fvm
user-invocable: true
description: Flutter SDK version management using FVM
metadata:
  version: "1.1.0"
  category: flutter-tool
  type: unit
  style: guide
  triggers: [fvm, Flutter version, SDK version, version management]
---

# Flutter FVM

Per-project Flutter SDK version management. Ensures the entire team uses the same Flutter version.

---

## Installation

```bash
# macOS (Homebrew)
brew tap btwld/fvm
brew install btwld/fvm/fvm

# Windows (Chocolatey)
choco install fvm

# or pub global
dart pub global activate fvm
```

---

## Quick Reference

### Key Commands

| Command | Description |
|--------|------|
| `fvm install <version>` | Install an SDK version |
| `fvm use <version>` | Set the project version |
| `fvm list` | List installed versions |
| `fvm releases` | List available versions |
| `fvm global <version>` | Set the global default version |
| `fvm doctor` | Diagnose the environment |

### Install and Use a Version

```bash
# check available versions
fvm releases --channel stable

# install a specific version
fvm install 3.50.4

# set the version for this project (creates .fvmrc); its Dart must meet `sdk:` in pubspec.yaml
fvm use 3.50.4

# run Flutter commands via FVM
fvm flutter doctor
fvm dart --version
```

---

## .fvmrc Configuration

```json
{
  "flutter": "3.50.4"
}
```

**Git policy:**
- `.fvmrc` — commit this file to share the version with the team
- `.fvm/` — add to .gitignore (local symlink only)

**.gitignore:**
```
.fvm/
```

---

## VSCode Setup

`.vscode/settings.json`:
```json
{
  "dart.flutterSdkPath": ".fvm/flutter_sdk"
}
```

---

## Rules

| Item | Rule |
|------|------|
| **Pin version** | Always specify the project version in `.fvmrc` |
| **Team sync** | Commit `.fvmrc` to Git |
| **IDE setup** | Point the IDE to `.fvm/flutter_sdk` |
| **CI/CD** | Run `fvm install && fvm flutter build apk` |

---

## Common Mistakes

| Wrong | Correct |
|---|---|
| Run `flutter doctor` directly | `fvm flutter doctor` |
| Commit the entire `.fvm/` directory | Commit only `.fvmrc` |
| Use the default VSCode SDK path | Set `dart.flutterSdkPath` in settings |
| No version pinned | Always run `fvm use <version>` |

---

## References

- [FVM Official Docs](https://fvm.app/)
- [Getting Started](https://fvm.app/documentation/getting-started/overview)

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
