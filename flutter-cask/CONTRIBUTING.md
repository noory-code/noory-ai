# Contributing to Flutter Cask

Thank you for your interest in contributing to Flutter Cask. This guide explains how to add a skill and
how to improve an existing one.

Development is paused: no new features or releases are planned. Open an issue before you start on
anything larger than a correction, so you know whether it can be merged.

Everything in this directory is written in English. The one exception is the `triggers` list of a skill,
which may hold phrases in other languages next to the English ones.

## Adding a skill

### 1. Run the generator

From the `flutter-cask/` directory, run `new-skill.py`:

```bash
python3 new-skill.py <skill-name> <package-name>
```

**Example:**
```bash
python3 new-skill.py flutter-dio dio
```

This creates the `skills/flutter-dio/` directory with a starter `SKILL.md`.

### 2. Skill layout

Every skill has this layout:

```
skills/flutter-example/
├── SKILL.md              # required: metadata and the guide
└── references/           # optional: detailed reference documents
    ├── advanced.md
    └── examples.md
```

### 3. Sections in SKILL.md

[scaffold/template/SKILL.md](scaffold/template/SKILL.md) is the single source for the section outline
(frontmatter, title, Installation, Quick Reference, Common Issues, References, Changelog), and
`new-skill.py` creates new skills from it. The notes below explain how to fill in each part.

#### Frontmatter

**Fields:**
- `name`: skill name in kebab-case, the same as its directory
- `description`: one line, 70 characters or fewer
- `metadata.version`: version of the skill itself, not of the package (for example "1.1.0")
- `metadata.category`: `flutter-lib` for a package, `flutter-firebase` for a Firebase package,
  `flutter-tool` for a command-line tool, `flutter-test` for testing
- `metadata.type`: `unit`
- `metadata.style`: `guide`
- `metadata.triggers`: list of keywords the skill covers

Claude Code chooses a skill by its `description` and ignores what is under `metadata`. Say in the
`description` what the skill is for; a keyword that appears only in `triggers` does not start it.

#### Installation

For a dev dependency:
```bash
flutter pub add dev:example_package
```

For a package that generates code with build_runner (such as freezed or json_serializable), add a Code
Generation section:
````markdown
## Code Generation

```bash
# one-time build
dart run build_runner build --delete-conflicting-outputs

# watch mode
dart run build_runner watch -d
```
````

#### Quick Reference

**Guidelines:**
- Cover the 3 to 5 most common use cases
- Use comments only to explain key concepts
- Give code that works as written
- Follow Flutter and Dart conventions

#### Common Issues

List problems people actually run into, each with its fix.

#### References (optional)

Keep this section only if the skill has a `references/` directory. The generator always writes it, with
a link to `references/example.md`, which does not exist yet: either point it at your documents or delete
the section.

### 4. The references directory (optional)

For a complex package, put additional documents in `references/`:

```
skills/flutter-example/references/
├── advanced.md          # advanced usage
├── patterns.md          # common patterns
└── troubleshooting.md   # problem solving
```

#### When to create a references directory

Create `references/` only if **two or more** of these are true:

1. **Three or more main use cases**: the package supports several distinct scenarios (for example,
   Provider, Notifier, and AsyncNotifier in Riverpod)
2. **Advanced patterns**: it needs guidance on complex patterns or architecture beyond basic usage (for
   example, nested routes and redirects in go_router)
3. **Code generation**: it generates code with build_runner and its annotations need explaining (for
   example, freezed and json_serializable)
4. **Platform-specific setup**: the native iOS or Android setup is complex (for example,
   firebase_messaging and AdMob)
5. **Quick Reference longer than 100 lines**: the code samples make SKILL.md hard to read

**Examples:**
- **Needs references**: riverpod (more than 5 use cases, advanced patterns), go-router (advanced
  patterns, more than 100 lines)
- **Does not need references**: package-info (2 use cases, simple), share (basic usage only)

**Note:** Only 8 of the 34 skills (32 package guides, `help`, and `update-flutter-skills`) have a
references directory. For most skills, SKILL.md is enough.

### 5. List the new skill

Add the skill to the tables in [README.md](README.md) and [skills/help/SKILL.md](skills/help/SKILL.md),
and to `PACKAGE_MAP` in [scripts/check-skill-versions.py](scripts/check-skill-versions.py) if it covers a
package on pub.dev.

Then raise the number of guides, now 32, and of skills, now 34, everywhere they are written:

- `README.md`, `METRICS.md`, `CONTRIBUTING.md` and `skills/help/SKILL.md` (its `description` too)
- the `description` in `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`
- in the repository root, `README.md` and `.claude-plugin/marketplace.json`

## Writing guidelines

### 1. Code samples
- Write code that works
- Follow Flutter and Dart conventions
- Keep samples clear and short
- Leave out unnecessary comments

### 2. Prose
- Write in plain, concise English
- Limit jargon to standard Flutter and Dart terms, such as widget and provider

### 3. Structure
- Follow the template
- Keep the order of the sections
- Format consistently

### 4. Metadata
- Put relevant keywords in `triggers`
- Keep `description` to 70 characters or fewer
- Leave `version` as the generator writes it. Later changes to a skill are recorded in
  [CHANGELOG.md](CHANGELOG.md), not in its version

## Improving an existing skill

1. Edit the skill's `SKILL.md`
2. Check that the code samples work with the latest version of the package
3. Update the Common Issues section
4. Add reference documents if the skill meets two or more of the criteria in
   [When to create a references directory](#when-to-create-a-references-directory)

## Testing

After adding or changing a skill:
1. Check the syntax of SKILL.md
2. Check that the code samples work
3. Run both sets of tests from the repository root. The first also checks that links to local files
   resolve; the second also checks the number of guides in the manifests, the marketplace and the root
   `README.md`:

   ```bash
   python3 -m unittest discover -s flutter-cask/tests -q
   python3 -m unittest discover -s tests -q
   ```

4. Add a line under `## Unreleased` in [CHANGELOG.md](CHANGELOG.md)

## Questions and suggestions

- Ask questions in [GitHub Issues](https://github.com/noory-code/noory-ai/issues)
- Start a discussion there before you open a pull request
- Look at the existing skills for examples

---

## Existing skills as examples

**Simple skills (no references):**
- `skills/flutter-connectivity/SKILL.md`
- `skills/flutter-package-info/SKILL.md`

**Complex skills (with references):**
- `skills/flutter-riverpod/` (6 reference documents)
- `skills/flutter-go-router/` (3 reference documents)
