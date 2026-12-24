---
name: flutter-melos
user-invocable: true
description: Flutter monorepo management using Melos
metadata:
  version: "1.1.0"
  category: flutter-tool
  type: unit
  style: guide
  triggers: [melos, monorepo, multi-package, workspace]
---

# Flutter Melos

A Flutter/Dart monorepo management tool. Handles inter-package dependencies, shared configuration, and running commands across all packages at once.

---

## Installation

```bash
# global install
dart pub global activate melos

# add to project
dart pub add dev:melos
```

---

## Quick Reference

### Root pubspec.yaml

```yaml
name: my_project
publish_to: none

environment:
  sdk: ^3.9.0  # melos 7 and 8 need Dart 3.9 or later

workspace:
  - my_project_entities
  - my_project_core
  - my_project_app
  - my_project_admin

dev_dependencies:
  melos: ^8.0.0  # 6.x does not read the melos section below

melos:
  scripts:
    # code generation
    generate:
      run: melos exec -c 1 --depends-on build_runner -- dart run build_runner build
      description: Run build_runner in all packages

    # tests
    test:
      run: melos exec --dir-exists=test -- flutter test  # fails in a package without a test folder
      description: Run tests in all packages

    # format
    format:
      run: melos exec -- dart format .
      description: Format all packages

    # analyze
    analyze:
      run: melos exec -- dart analyze
      description: Analyze all packages
```

### Package pubspec.yaml

```yaml
name: my_project_entities
description: Domain entities

environment:
  sdk: ^3.13.0  # freezed 4 needs Dart 3.13 or later

resolution: workspace  # required!

dependencies:
  freezed_annotation: ^3.1.0

dev_dependencies:
  build_runner: ^2.17.0
  freezed: ^4.0.0
```

---

## Key Commands

| Command | Description |
|--------|------|
| `melos bootstrap` | Install dependencies and link packages |
| `melos clean` | Clean all packages |
| `melos exec -- <cmd>` | Run a command in all packages |
| `melos run <script>` | Run a defined script |
| `melos list` | List packages |

### exec Options

```bash
# sequential execution (required for build_runner, etc.)
melos exec -c 1 -- dart run build_runner build

# specific packages only
melos exec --scope="my_project_entities" -- flutter test

# packages with a specific dependency
melos exec --depends-on="freezed" -- dart run build_runner build
```

---

## Folder Structure

```
my_project/
├── pubspec.yaml              # root (workspace definition and melos section)
├── my_project_entities/
│   └── pubspec.yaml          # resolution: workspace
├── my_project_core/
│   └── pubspec.yaml
├── my_project_app/
│   └── pubspec.yaml
└── my_project_admin/
    └── pubspec.yaml
```

---

## Rules

| Item | Rule |
|------|------|
| **resolution** | All packages must have `resolution: workspace` |
| **workspace** | List all package paths in the root pubspec.yaml |
| **version sync** | List shared versions in the root under `melos:` > `command:` > `bootstrap:` > `dependencies:` (or `dev_dependencies:`); `melos bootstrap` copies them into the packages that use them |
| **scripts** | Define repetitive tasks as melos scripts |

---

## Common Mistakes

| Wrong | Correct |
|---|---|
| Missing `resolution: workspace` | Add it to all packages |
| Running `flutter pub get` in every package | Run `melos bootstrap` once, from the root |
| A dependency listed only in the root pubspec.yaml | Each package lists the ones it imports; share the versions as above |
| Running build_runner without `-c 1` | Use `melos exec -c 1` for sequential execution |

---

## References

- [Melos Official Docs](https://melos.invertase.dev/)
- [Getting Started](https://melos.invertase.dev/getting-started)

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
