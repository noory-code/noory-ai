# pencil-m3-flutter

> **Development paused.** No new features or releases are planned. Existing installs keep working, and
> the code stays in this repository.

A plugin for Claude Code and Codex that sets up a Material Design 3 (M3) design system for a
Flutter app.

[Pencil](https://www.pen.dev), now called pen.dev, is a design app that AI agents can drive through its
MCP server. This plugin connects it with your coding agent. From one seed color it gives you:

- **A Pencil library for your app**: 166 M3 components in your colors, with your logo.
- **Flutter theme code** in the same colors: six color schemes (light and dark, each in standard,
  medium and high contrast), an `AppTheme`, and tokens for spacing, corners, elevation and icon sizes.
- **A `design` skill in your project** that turns "make a login screen" into a prompt for Pencil's
  AI chat, following the M3 rules.

---

## Skills

| Skill | What it does |
|------|------|
| `pmf-init` | Sets up everything for one app, step by step. Start here |
| `pmf-change-seed-color` | Changes the seed color and updates the Pencil variables and the Flutter code together |
| `pmf-change-logo` | Replaces the logo (AI-generated, an image file, or text initials) |
| `design-guide` | The M3 rules that your project's `design` skill builds on. You do not call it yourself |

---

## Requirements

### 1. The Pencil app and its MCP server

Install [Pencil](https://www.pen.dev/downloads) (pen.dev; macOS, Windows or Linux). Open any `.pen` file
in it, turn on Claude Code CLI or Codex CLI under **Settings → MCP**, and restart your agent. `pencil`
should now be in the agent's list of MCP servers (`/mcp` in Claude Code). Keep Pencil open while you use
the skills; `pmf-init` opens the right file for you.

Without Pencil, `pmf-init` stops after it has copied the library. You can still ask your agent for the
Flutter theme alone: "Make the theme files for #6750A4 with the plugin's `gen_dart.py`".

### 2. Python 3.9+ and one package

The skills calculate the palette and generate the Dart code with Python. The only package they need is
`materialyoucolor`, which provides HCT, Material's color algorithm:

```bash
python3 -m pip install materialyoucolor
```

If pip stops with `externally-managed-environment` (Homebrew, recent Debian and Ubuntu), your system does
not let pip change its Python. Use a virtual environment, a separate folder of packages:

```bash
python3 -m venv ~/.venvs/pencil-m3
source ~/.venvs/pencil-m3/bin/activate
python3 -m pip install materialyoucolor
```

On Debian and Ubuntu the first command may ask you to install `python3-venv` with `apt`. Start your agent
from a terminal where you ran the `source` line; without it, the skills do not find the package.

On Windows, Python from python.org has no `python3` command, or `python3` opens the Microsoft Store. Use
`python` instead in the commands here; the skills do the same.

The skills run `python3`, so install the package for the interpreter that `python3` starts in your
agent's shell. This should print `ok`:

```bash
python3 -c "import sys; sys.path.pop(0); import materialyoucolor; print('ok')"
```

### 3. A Flutter project

Run the skills from your Flutter project's root. The generated `theme.dart` uses `google_fonts`. Which
version you need depends on the Material library of your app:

```bash
# pubspec.yaml lists material_ui (projects made with Flutter 3.50 or later)
flutter pub add google_fonts

# it does not: your code imports package:flutter/material.dart
flutter pub add "google_fonts:<9.0.0"
```

The generated files import the same library as your app. If you
[move your app to `material_ui`](https://docs.flutter.dev/release/breaking-changes/material-ui-and-cupertino-ui)
later, add the newest `google_fonts` and run `pmf-change-seed-color` with the same color.

---

## Quick start

### 1. Install the plugin

Claude Code (type these in a session):

```text
/plugin marketplace add noory-code/noory-ai
/plugin install pencil-m3-flutter@noory-ai
```

Codex (run these in a terminal, then start a new session):

```text
codex plugin marketplace add noory-code/noory-ai
codex plugin add pencil-m3-flutter@noory-ai
```

### 2. Set up your app

In Claude Code:

```
/pencil-m3-flutter:pmf-init
```

In Codex, pick `pmf-init` in the skill picker, or ask "Initialize a Pencil M3 Flutter design system".

The skill checks Python, then goes through these steps with you:

1. **Three questions**: where to save the library (default `pencil/`), the app name (default: `name` in
   your `pubspec.yaml`), and where to put the Dart code (default `lib/src/design/`).
2. **Library**: copies the plugin's M3 library to `<appname>-design-guide.lib.pen`, checks the Pencil
   connection, and opens the copy in Pencil.
3. **Seed color**: asks for a hex color such as `#6750A4`, updates the library's colors, and generates
   the Dart files.
4. **Logo**: AI-generated, an image file, or text initials. Convert an SVG to PNG or JPG first; the
   skill shows how.
5. **Pub workspace**: if your root `pubspec.yaml` has a `workspace:` list, it tells you to add the app.
6. **`design` skill**: writes the project skill for Claude Code and Codex.

With the default answers, these files appear in your project:

```
pencil/<appname>-design-guide.lib.pen    # your app's Pencil library
pencil/icon_flutter.png                  # the library's logo picture, until you set your own
lib/src/design/
├── semantic_color_palette.dart          # raw palette values
├── theme_colors.dart                    # the 6 ColorScheme variants
├── theme.dart                           # AppTheme (ThemeData)
├── tokens.dart                          # Spacing / Radius / Elevation / IconSize / Opacity / ButtonSize / Thickness
└── <appname>_ui.dart                    # exports the 4 files above
lib/src/<appname>_ui.dart                # exports lib/src/design/<appname>_ui.dart
.claude/skills/design/SKILL.md           # project design skill for Claude Code
.agents/skills/design/SKILL.md           # the same skill for Codex
```

Then finish two things by hand:

- Fill in the `## Project-Specific Rules` section of both `SKILL.md` files: your own components and
  their ids, screens you use often, brand details. Keep the two files the same.
- In Pencil, create a file for your screens, for example `<appname>-screens.pen`, and import
  `<appname>-design-guide.lib.pen` into it.

### 3. Design a screen

Use the project's `design` skill:

```
/design Make a login screen
```

1. It prints a prompt. It does not draw anything itself.
2. Paste the prompt into Pencil's AI chat, with your screens file open. Pencil's AI builds the screen.

---

## Using the generated code

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

// Set up MaterialApp
MaterialApp(
  theme:     AppTheme.light,
  darkTheme: AppTheme.dark,
  themeMode: ThemeMode.system,
)

// Colors
final cs = Theme.of(context).colorScheme;
cs.primary      // brand color
cs.surface      // background
cs.onSurface    // text

// Design tokens
EdgeInsets.all(AppSpacing.base)         // 12dp
BorderRadius.circular(AppRadius.md)     // 16dp
AppElevation.level1                     // 1dp
AppIconSize.md                          // 24dp
```

`<app>` is your app's pub package name. The files are generated: the next color change overwrites them,
so keep your own code elsewhere.

### If your app already has a theme

Nothing in your app changes until you use the new classes. Files that the plugin did not make are never
overwritten: if the folder you choose has its own `theme.dart` or `tokens.dart`, the skill asks for another.

- To keep your settings and take only the colors, change one line of your own theme:
  `colorScheme: ThemeColors.lightScheme` (and `darkScheme` in the dark theme).
- To start from the generated theme and add your settings: `AppTheme.light.copyWith(...)`.
- If your app has a class called `AppTheme` too, import the generated file with a prefix:
  `import 'package:<app>/src/design/<appname>_ui.dart' as design;`, then `design.AppTheme.light`.

### Running `pmf-init` again

It keeps the library file and the project rules in the `design` skill that it finds, and makes the Dart
files again. To start over, rename `<appname>-design-guide.lib.pen` first.

---

## Changing the color or logo later

### Seed color

Open `<appname>-design-guide.lib.pen` in Pencil, then name that file in the request:

```
/pencil-m3-flutter:pmf-change-seed-color Change <appname>-design-guide.lib.pen to #6750A4
```

Without a file name, the skill works on the plugin's own `material-design-guide.lib.pen` and not on your
app's library. It asks for the Dart folder when it does not know it; the default is `lib/src/design/`.

The skill:

1. calculates the new palette with `hct_palette.py`
2. updates the palette and the light and dark Color Scheme in Pencil. The medium and high contrast
   schemes there take their colors from the same palette, so they change with it
3. generates the Dart files again with `gen_dart.py`, from the variables in the Pencil file

### Logo

Open your app's library in Pencil, then run:

```
/pencil-m3-flutter:pmf-change-logo
```

It replaces the reusable `logo` component, so every instance changes at once.

---

## What is in this folder

| Path | Contents |
|------|------|
| `skills/` | The four skills |
| `pencil/material-design-guide.lib.pen` | The M3 library that `pmf-init` copies |
| `pencil/md3calc/hct_palette.py` | Seed color → M3 palette as JSON |
| `pencil/md3calc/gen_dart.py` | Palette → Flutter Dart files |
| `pencil/guide/` | Guides for 31 M3 components and 8 token systems: when to use each, its specs, and Flutter code. Start with [`_overview.md`](pencil/guide/_overview.md) |
| `lib/src/` | A sample of the Dart code, made with the seed `#E91E63` |

The skills call the Python scripts for you. `lib/src/` is for reference only; your app gets its own copy
from `pmf-init`:

```
lib/src/
├── semantic_color_palette.dart  # Layer 1 — raw palette values (sample seed #E91E63)
├── theme_colors.dart            # Layer 2 — the 6 ColorScheme variants
├── theme.dart                   # Layer 3 — AppTheme (ThemeData)
└── tokens.dart                  # Spacing / Radius / Elevation / IconSize / Opacity / ButtonSize / Thickness
```
