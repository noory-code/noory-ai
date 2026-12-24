# flutter-cask

> **Development paused.** No new features or releases are planned, and the samples were last compared with
> the packages' documentation in December 2026. Existing installs keep working, and the code stays in this
> repository.
> [What that means for you](#what-development-paused-means).

flutter-cask is a plugin for the coding agents Claude Code and Codex. It gives the agent 32 short
guides to packages and tools that Flutter apps often use, such as Riverpod, go_router, Freezed, and
Firebase. When you ask for something one of them covers, the agent can follow a guide with the install
command, platform setup, code samples, and common problems, instead of working from memory alone.

It is for people who build Flutter apps with one of those agents. The plugin is Markdown files: it
starts no server, runs nothing in the background, and adds nothing to your app by itself.

## Installation

You need Claude Code or Codex, and a Flutter project to work in. The plugin installs into the agent,
not into your project.

### Claude Code

Type these in a Claude Code session:

```
/plugin marketplace add noory-code/noory-ai
/plugin install flutter-cask@noory-ai
```

If Claude Code asks you to reload, run `/reload-plugins`.

### Codex

Run these in your terminal, then start a new Codex session:

```text
codex plugin marketplace add noory-code/noory-ai
codex plugin add flutter-cask@noory-ai
```

### After installing

Nothing changes in your project, and there is nothing to configure. The agent now knows the name and
one-line description of each skill, and reads a full guide only when a request calls for it. To check
that it worked, ask "What is flutter-cask?" and the agent should answer with the list of guides.

## Using a skill

Open your Flutter project in Claude Code or Codex and say what you want. You do not have to name a
skill:

> Add a counter to the home page. Use Riverpod for the state.

The agent matches this to `flutter-riverpod` and works from that guide. For this request the guide
tells it to:

1. Add the packages: `flutter pub add flutter_riverpod`, `riverpod_annotation`, and the
   `riverpod_generator` and `build_runner` dev dependencies.
2. Write a `Counter` notifier with the `@riverpod` annotation, wrap the app in `ProviderScope`, and
   read the counter from a `ConsumerWidget`.
3. Generate the provider code with `dart run build_runner build --delete-conflicting-outputs`.

Your usual permission settings for editing files and running commands still apply.

If the agent does not pick the guide up, name it. In Claude Code, type the plugin name and the skill
name:

```text
/flutter-cask:flutter-riverpod Add a counter to the home page
```

In Codex, type `$` and choose the skill from the list, or write "use the flutter-riverpod skill" in
your request.

## Skills

There are 34 skills: the 32 guides, `help`, which lists them, and `update-flutter-skills`, which is for
maintaining the plugin.

| Category | Skills |
|----------|--------|
| State Management | `flutter-riverpod` |
| Routing | `flutter-go-router` |
| Firebase | `flutter-firebase-analytics`, `flutter-firebase-crashlytics`, `flutter-firebase-messaging`, `flutter-firebase-performance` |
| Storage | `flutter-hive`, `flutter-secure-storage` |
| UI | `flutter-screenutil`, `flutter-shimmer`, `flutter-svg`, `flutter-google-fonts`, `flutter-pinput`, `flutter-quill` |
| Media | `flutter-image-picker`, `flutter-cached-image`, `flutter-webview` |
| Notifications | `flutter-local-notifications` |
| Location | `flutter-geolocator` |
| Device | `flutter-package-info`, `flutter-connectivity`, `flutter-quick-actions`, `flutter-share` |
| Monetization | `flutter-admob`, `flutter-in-app-purchase` |
| Testing | `flutter-test-unit`, `flutter-test-widget`, `flutter-test-integration` |
| Data | `flutter-freezed` |
| Infra | `flutter-fvm`, `flutter-melos`, `flutter-talker` |
| Meta | `help`, `update-flutter-skills` |

## What "development paused" means

- **You can still install and use it.** The guides are plain text and need no service that could be
  switched off.
- **A sample can be behind the current package.** The guides were written in March 2026. In December
  2026 the samples were read against the documentation of the versions listed in the
  [changelog](CHANGELOG.md) and corrected, but not compiled, and `flutter pub add` installs the newest
  version. If a sample does not compile, ask the agent to check the package's changelog on pub.dev.
- **New Flutter projects use `material_ui`.** Since Flutter 3.50 a new project imports its widgets from
  `package:material_ui/material_ui.dart` in place of `package:flutter/material.dart`. Most samples work with
  either; a guide says so where its package accepts only one.
- **No new guides are planned.** The last release, 1.3.0 in July 2026, added Codex support. Problems
  found since then are corrected in this repository and listed under "Unreleased" in the
  [changelog](CHANGELOG.md).

## Maintenance

This section is for people who work on the plugin itself. See also [CONTRIBUTING.md](CONTRIBUTING.md).
The `update-flutter-skills` skill is for them too: it edits the guides in a clone of this repository.

### Version check

No version check runs automatically. Run it yourself from `flutter-cask/` in a clone:

```bash
python3 scripts/check-skill-versions.py
```

It looks up the latest version of 29 of the 32 packages on pub.dev (the three testing guides are not
included) and saves a table to `version-report.md` in the current directory. The guides do not record a
package version, so the `Documented` column shows the version of the skill itself and every skill is
reported as `needs update`. Only the `Latest` column is useful.

## Feedback

Open an issue in the noory-ai repository to:

- **Report on a guide**: [tell us](https://github.com/noory-code/noory-ai/issues/new) which one you
  used, and whether it helped or was wrong.
- **Ask for a new guide**: [name the package](https://github.com/noory-code/noory-ai/issues/new) you
  would like covered.

While development is paused, a request may not lead to a change. Feedback helps decide which guides
matter most and which categories to extend if work resumes; [METRICS.md](METRICS.md) describes how.
