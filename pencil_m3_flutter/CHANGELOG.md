<!-- Sections before 1.0.0 gained lines before `release_plugin.py --check-released` existed. -->
<!-- check-released-since: 1.0.0 -->

## Unreleased

- Compiled the Flutter code of all guides, and the generated theme in an app with `material_ui` and in one with
  `flutter/material.dart`, with Flutter 3.50.4. The theme needed no change. Fixed in the guides:
  - `top-app-bar.md`: the Back buttons called `context.pop()`, which exists only with the go_router package.
  - `radio-button.md`: `groupValue` and `onChanged` on each radio are deprecated; it uses `RadioGroup`.
  - `lists.md`, `tooltips.md`: a sample with dividers and one with a trailing comma did not work when pasted.

## 1.1.2 — 2026-12-24

### Changed

- The checks of `pmf-init` use Python's own modules and installed packages only.

## 1.1.1 — 2026-12-24

- Plugin description: it names pen.dev, the new name of Pencil, and says that Python 3 is needed.
- Plugin description: Codex users did not see that development is paused. Both hosts now show it,
  followed by what the plugin does in plain words.
- Start the release check at 1.0.0: the 0.8.0 section gained a line after its release, before
  `release_plugin.py --check-released` existed, so the check the repository `CLAUDE.md` gives
  for a release branch failed on this plugin (`W-00000462`, DE-00000117).
- Pause development. No new features or releases are planned; the plugin stays installable and
  its code stays in the repository.
- `lib/src/semantic_color_palette.dart`: `tertiary95` was `#FEFFD4`, a greenish yellow; the Pencil
  library has `#FFEFD4`. High-contrast light and dark themes use this tone.
- `gen_dart.py --from-json`: it crashed with `TypeError: unhashable type: 'dict'` on variables whose
  theme is an object, the way the `.pen` file stores them, and on a variable that has no themes.
- `gen_dart.py`: a color with alpha, such as `#BB0066FF`, became a different color
  (`0xFFBB0066FF`, read by Flutter as translucent blue). `#RRGGBBAA` and `#RGB` are now converted,
  and a value that is not a hex color stops the run before any file is written.
- `gen_dart.py`: on Windows with a cp949 or cp1252 console encoding it stopped after the first of the
  Dart files, because the check mark in its output could not be printed.
- `pmf-change-seed-color`: the seed was shown unquoted, so the shell dropped `#6750A4` as a comment and
  the palette came out for the default pink. The command is quoted, the output example has the real
  keys, and the scheme table uses the library's `inverseOnSurface` instead of two variables it lacks.
- `pmf-change-logo`: the skill looked for a component named `Logo`, but the library's is `logo`, so it
  could create a second one no screen uses. The SVG conversion for Linux and Windows used Pillow, which
  cannot open SVG; it now uses `rsvg-convert` and ImageMagick.
- `pmf-init`: the workspace check crashed on Windows when `pubspec.yaml` holds Korean text.
- `README.md`: the generated project skill is called with `/design`, not `/<appname>:design`.
- `pencil/guide/`: the Flutter samples imported `package:flutter_design`, which does not exist; they
  import the barrel file `pmf-init` generates. `_colors.md` described `AppColors` and
  `AppSemanticColors`, which are not generated, and the carousel sample called
  `CarouselController.nextItem()`, which Flutter does not have.
- `pencil/guide/`: spacing and corner samples named tokens whose size differed from the size written
  beside them (`AppSpacing.base // 16dp` is 12dp) and from the library's components. They now name the
  token with the stated size.
- `lib/flutter_design.dart` was empty, so importing the Dart package gave no classes. It exports the
  four files in `lib/src/`.
- `pencil/guide/`, `lib/src/`, `example/` and `pubspec.yaml`: the guides, the Pencil AI prompts in them,
  the code comments and the sample UI text were in Korean. They are in English. The prompt section of a
  guide is now headed "Pencil Prompt".
- `README.md`: rewritten in English for a first-time reader, with the full requirements, the first run
  step by step, and the files that appear in your project. It named a `design` skill section by a Korean
  heading that the generated file does not have, and said that `material-design-guide.lib.pen` must be
  open in Pencil, though `pmf-init` opens the app's own copy.
- `pmf-init`: with the recommended save path `pencil/`, copying the library failed when the folder did
  not exist yet. The step now creates it.
- `pencil/material-design-guide.lib.pen`: the text in the library was in Korean, so every new app started
  with Korean labels in 13 components (tabs, sheets, lists, search, the Extended FAB and others), and the
  note that tells Pencil's AI how to use the library was Korean too. All 633 strings are in English.
- `pencil/material-design-guide.lib.pen`: the code samples in the guide frames imported
  `package:flutter_design`, which does not exist, and the color frame named `AppColors`, which is not
  generated. They show the barrel file `pmf-init` generates, `SemanticColorPalette` and `ThemeColors`.
  Five samples and table rows paired a token with another token's size (`AppSpacing.base // 16dp` is 12dp).
- `gen_dart.py`: the Flutter color schemes left out 19 of the 46 color roles the Pencil library defines
  (`surfaceDim`, `surfaceBright`, the surface containers, `surfaceTint` and the `Fixed` roles), so Flutter
  picked its own colors for them. All 46 are set, to the tones the library uses. This changes
  `surfaceContainerHighest`, and `ThemeColors` has the container roles in place of `surfaceVariant`.
- `hct_palette.py`: 11 `neutral` tones that the library's surface roles use were not calculated, so those
  roles could not follow a new seed color. They are in the output, and in the generated Dart palette.
- `hct_palette.py`: a seed with a missing digit, such as `#6750A`, gave the palette of another color with no
  error. A seed that is not `#RRGGBB` stops the run with a message, and `#RGB` is accepted.
- `gen_dart.py`: a missing or empty JSON file, or a missing palette variable, ended in a Python traceback,
  and a missing `seed` came out as black. The run now stops and names what is missing. It also found no
  variables at all when the first one had no value.
- `gen_dart.py`: `--barrel "Bob's App"` wrote Dart that does not compile, `--barrel tokens` overwrote
  `tokens.dart`, and `--out .` overwrote the barrel file with a broken one. The name may hold only lowercase
  letters, digits and underscores. The header of a generated file names the skill that makes it again, not
  a script path that your project does not have.
- `pmf-change-seed-color`: after a color change some surface roles kept the old seed's tint in the medium
  and high contrast schemes, and several container levels got the same color in light and dark. The skill
  sets the 11 extra `neutral` tones and gives each level its own tone. Run it again with the same color to
  correct an app that was set up earlier. The `README.md` said that the contrast schemes do not change;
  they do.
- `pmf-change-logo`: the steps for text initials put them into the picture's rectangle and were written for
  a 192x192 logo. They now replace the picture inside the 1024x1024 `logo` frame. Not tried in Pencil.
- `pmf-init`: with a Windows path, or an apostrophe in the path, the check for the plugin's files said that
  the plugin is not installed.
- `pmf-init`: the logo picture was not copied with the library, so the copy's logo pointed at nothing.
- `pmf-init`: the app name defaults to `name` in `pubspec.yaml`, because a folder name can hold characters
  that a Dart file name cannot. A comment that contains `workspace:` no longer counts as a pub workspace.
- `pmf-init`, `pmf-change-seed-color`: the commands failed when the plugin's path has a space, and one
  changed into the plugin's folder, where a later step could write the Dart files.
- `pencil/guide/`: some names did not match the library's: `$elevation/0` to `$elevation/5`,
  `$onInverseSurface`, `Switch/On/WithIcon`, `Switch/Off/WithIcon`, and the `Focused` text fields.
- `README.md`: it dated the last feature work to March 2026, but Codex support came in July. It also says
  what to do when `pip` refuses to install the package.
- `gen_dart.py`: the theme did not compile in a project made with Flutter 3.50 or later. Such projects use the
  `material_ui` package, whose `ThemeData` is another class than the one in `package:flutter/material.dart`.
  The generated files now import `material_ui` if the app's `pubspec.yaml` lists it. The `README.md` and
  `pmf-init` say which `google_fonts` goes with which: version 9 needs `material_ui` (checked against
  material_ui 1.14.0 and google_fonts 9.0.0).
- `gen_dart.py`: in a folder that already held the app's own `theme.dart` or `tokens.dart`, such as the
  suggested `lib/core/theme/`, it replaced them without a word. It now stops, writes nothing and names them.
- `pencil/material-design-guide.lib.pen`: Pencil showed other colors than the Flutter code had. 79 palette
  colors had up to 5 values left over from earlier seeds; Pencil shows the last one, the Dart files used the
  first. For example, `primary` was `#B12362` in Pencil and `#B3006A` in Flutter. Each color has one value now.
  `pmf-change-seed-color` says how to set the leftover values in a library made earlier.
- `pencil/material-design-guide.lib.pen`: the segmented buttons were called `seg2comp`, `seg3comp` and
  `seg4comp`, so the names in the guide found nothing. They are `SegmentedButtons/2Segments` and so on.
- `pencil/material-design-guide.lib.pen`, `pencil/guide/top-app-bar.md`: the small and centered app bars were
  56 high; Material 3 says 64. Flutter's own default is 56, so the notes give `AppBar(toolbarHeight: 64)`.
- `pencil/material-design-guide.lib.pen`, `pencil/guide/text-fields.md`: the sample amount was in Korean won and
  the sample phone number Korean. They are a euro amount and a made-up UK number.
- Pencil has become pen.dev, and the links led to `pencil.ai`, which is not its address. Its MCP server is still
  called `pencil`, but newer versions have other tools: `pmf-init` said "Cannot connect to Pencil" although it was
  running. The skills now name the new tools beside the old ones. Taken from the pen.dev documentation of
  December 2026, not tried in the app.
- `pmf-init`: run a second time, it copied the plugin's library over the app's own, with every component, color
  and logo in it, and replaced the `design` skill with its project rules. It keeps both now.
- `README.md`: says what to do on Windows, where Python often has no `python3`, in an app that already has a
  theme, and without Pencil, and gives the virtual environment as three commands. `pmf-init` told the user
  only to run `pip install`, which Homebrew, Debian and Ubuntu refuse.

## 1.1.0 — 2026-07-12

### Added
- Codex plugin manifest and Codex marketplace installation instructions
- Shared host contract for question, shell, file, and Pencil MCP capability mapping
- Dual project-skill generation under `.claude/skills/` and `.agents/skills/`

### Changed
- Resolve bundled scripts from the active skill path instead of assuming
  `CLAUDE_PLUGIN_ROOT` exists in the agent shell

---

## 1.0.2 — 2026-03-20

### Fixed
- Translate all 4 skill bodies from Korean to English (CLAUDE.md compliance)
- Add `metadata` blocks to all 4 skills (version, category, type, triggers)
- Add `"skills"` field to plugin.json for consistency
- Replace macOS-only `sips` in pmf-change-logo with cross-platform alternatives
- Replace `/tmp/` hardcoded path in pmf-change-seed-color with `tempfile.gettempdir()`
- Replace `grep -q` in pmf-init with Python pathlib check

---

## 1.0.1 — 2026-03-18

### Fixed
- Remove invalid `"skills"` field from `plugin.json` manifest
- Replace LICENSE placeholder with actual MIT license text
- Rewrite `design-guide` skill description as declarative language (was trigger-style, but `user-invocable: false`)
- Replace `ls` shell command with Python file existence check in `pmf-init` Step A-3

---

## 1.0.0

### Fixed

- `gen_dart.py --from-json`: support native `get_variables()` dict format (was: only list format)
- Hardcoded `pencil_m3_flutter/` paths → `${CLAUDE_PLUGIN_ROOT}/` in all skills
- Pencil MCP reconnection guidance in init Step 2-2
- SVG limitation warning in `pmf-change-logo` Case B
- Logo node fallback: auto-create image node if missing inside Logo component
- `get_variables()` large result handling: file-based workflow documented
- Barrel file parent re-export: generates `lib/src/app_ui.dart` re-exporting `lib/src/design/app_ui.dart`
- Flutter workspace registration step added to init (Step 5)

---

## 0.9.0

### Changed

- Rename skills with `pmf-` prefix: `pmf-init`, `pmf-change-seed-color`, `pmf-change-logo`
- Callable as `/pmf-init`, `/pmf-change-seed-color`, `/pmf-change-logo`

---

## 0.8.0

### Changed

- Revert skill names to original: `init`, `change-seed-color`, `change-logo`
- Set `design-guide` to `user-invocable: false` (base layer for project design skills, not directly callable)

---

## 0.7.0

### Fixed

- Reorder init steps — file copy before Pencil MCP check
- Split environment validation: Group A (Python) upfront, Group B (Pencil) deferred to Step 2-2

---

## 0.6.0

### Changed

- Rename plugin from `pencil-flutter-m3` to `pencil-m3-flutter`
- Directory: `pencil_flutter_m3/` → `pencil_m3_flutter/`
- Install: `/plugin install pencil-m3-flutter@noory-ai`

---

## 0.5.0

### Changed

- Rename plugin from `pencil-material` to `pencil-m3-flutter`
- Directory: `pencil_material/` → `pencil_m3_flutter/`
- Install: `/plugin install pencil-m3-flutter@noory-ai`
- All skill references, script paths, and docs updated

---

## 0.4.0

### Added

- `gen_dart.py`: `--from-json` mode — reads `.pen` `get_variables()` JSON export to generate Dart code, making `.pen` file the single source of truth (SSOT) for color values
- `init` Step 1: present choices with recommended defaults instead of free-text input (save path, app name, Flutter lib path)
- `init` Steps 2–4: completion messages before advancing to next step

### Changed

- `change-seed-color` Step 5: use `get_variables()` → `--from-json` 2-step flow instead of computing from seed hex directly
- `init` Step 3: delegate Dart generation via `.pen` SSOT flow

---

## 0.3.0

### Fixed

- `init` Step 2: replace empty file creation with copy-from-`material-design-guide.lib.pen` flow — new app library starts with all 166 M3 components and Color Scheme variables
- `gen_dart.py`: add `--barrel <name>` option to generate a barrel file `<name>.dart` that re-exports all 4 theme files
- `init` Step 3: pass `--barrel <appname>_ui` when delegating to `change-seed-color`
- `change-seed-color` Step 5: document `--barrel` option and default path convention (`lib/src/design/`)

---

## 0.2.0

### Added

- `init` skill: environment pre-check step (Step 0) — validates Pencil MCP connectivity, Python 3.9+, `materialyoucolor` package, and script file existence before onboarding begins

### Fixed

- `init`: removed duplicate Dart code generation — `change-seed-color` now owns the full flow (Pencil variables + Dart files); redundant `gen_dart.py` call in `init` Step 4 removed
- `init` Step 1: added `flutter_lib_path` collection so it is available for `change-seed-color` delegation in Step 3
- `change-seed-color`: target file clarified — public library when run standalone, new app `.lib.pen` when delegated from `init`
- Plugin registered to `noory-ai` marketplace (`/plugin install pencil-m3-flutter@noory-ai`)

---

## 0.1.0

### Added

- Claude Code plugin (`pencil-m3-flutter`) with 4 skills:
  - `init` — one-stop onboarding: creates app `.lib.pen`, sets seed color, logo, and generates project `design` skill
  - `design-guide` — M3 Expressive base rules + component ID reference + prompt generation methodology + optional Pencil MCP direct execution
  - `change-seed-color` — recalculates M3 palette and syncs both Pencil variables and Flutter Dart files
  - `change-logo` — replaces Logo reusable component (AI / image / initials)
- `pencil/md3calc/hct_palette.py` — seed color → M3 palette JSON via HCT algorithm
- `pencil/md3calc/gen_dart.py` — palette JSON → Flutter Dart files (`semantic_color_palette.dart`, `theme_colors.dart`, `theme.dart`, `tokens.dart`)
- `pencil/material-design-guide.lib.pen` — 166 M3 components + Color Scheme variables + M3 Expressive Guide frame with Context node
- `pencil/guide/` — 31 component guides + 8 token system guides (Markdown)
- Project `design` skill template — generated by `init`, outputs Pencil AI prompts for screen design

### Reference implementation (`lib/src/`)

- `semantic_color_palette.dart` — 3-layer color architecture Layer 1 (seed: #E91E63)
- `theme_colors.dart` — Layer 2, 6 ColorScheme variants (light/dark/mc/hc)
- `theme.dart` — Layer 3, AppTheme with M3 type scale
- `tokens.dart` — AppSpacing / AppRadius / AppElevation / AppIconSize / AppOpacity
