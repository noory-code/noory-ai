# Changelog

## Unreleased

## 1.3.2 — 2026-12-24

- Compiled every Dart sample with Flutter 3.50.4 and the package versions that `flutter pub add` installs today
  (226 samples in 32 guides), and ran what can run without a device. An iOS app with the 17 packages that have native
  parts was built too, and an Android one with all but `flutter_local_notifications`. Until now the samples were read
  against documentation only. Fixed:
  - Did not compile or generate: `flutter-go-router` (all route annotations on one class; `context.read`, which needs
    another package), `flutter-freezed` (a `StateError` variant hid Dart's own class), `flutter-talker`
    (`observers:` is `observer:`), and missing imports, install lines or `...` placeholders in 15 guides.
  - Compiled but did the wrong thing: `flutter-hive` stored one object under two keys, which throws;
    `flutter-firebase-analytics` and `flutter-firebase-performance` never initialized Firebase; turning Crashlytics or
    Performance off in a debug build also stayed off in a release build on that device; `flutter-quick-actions` lost the
    action that started the app; the `flutter-shimmer` card drew as one solid block; the `flutter-go-router` shell
    samples opened on "Page Not Found"; `flutter-pinput` kept showing the error after a correct code; the scroll sample
    of `flutter-test-widget` failed on a page with a text field; the `flutter-melos` test script stopped at a package
    without tests; `flutter-in-app-purchase` listened for purchases too late; `flutter-share` passed the position of the
    whole page.
  - `flutter-firebase-messaging`: `getToken()` and `onTokenRefresh` are deprecated in firebase_messaging 17. The guide
    registers with `register()`, names the two settings this needs, and links Firebase's guide for apps that use tokens.
    The iOS build failed without `import firebase_messaging` in `AppDelegate.swift`, which the guide did not mention.
  - `flutter-secure-storage`: 11.2 no longer needs `compileSdk` 37, which 11.0 did.
  - `flutter-connectivity`: the internet check looked up google.com, which some countries block. It uses your own server.
  - `flutter-fvm`: the example version 3.24.0 is too old for a new project.
  - build_runner 2.17 removed `--delete-conflicting-outputs`; no guide passes it any more.
- `scripts/compile_samples.py`: compile and test every Dart sample, on each change to a guide and once a month with
  the newest package versions.
- `README.md`, `help`: say that the samples were compiled, with which Flutter version, and what was only read.

## 1.3.1 — 2026-12-24

- Plugin description: Codex users did not see that development is paused. Both hosts now show it,
  followed by what the plugin does in plain words.
- Pause development. No new features or releases are planned; the plugin stays installable and
  its code stays in the repository.
- `new-skill.py`: it stopped with "Template file not found" on every run, because the template moved
  to `scaffold/template/` in 1.2.2. It now reads the template there and works from any directory.
  `CONTRIBUTING.md` starts it with `python3`, since the file is not executable.
- `scripts/check-skill-versions.py`: it reported "All skills are up to date" when pub.dev could not be
  reached or when it was started outside `flutter-cask/` and checked nothing. It now finds the skills
  from any directory, says how many it could not check, and exits with 1.
- Fix code samples that could not compile, whatever the package version: the `flutter-freezed` switch,
  the `flutter-riverpod` family (`update` clashed with the base class), stream (`ChatPage` had no
  constructor) and testing (`_$TodoList` is private) references, the `flutter-svg` precache sample (an
  API flutter_svg 2.0 removed while the other samples use 2.x), the `flutter-talker` observer setting
  `printProviderCreated` (it is `printProviderAdded`), and the Firebase samples that used
  `Firebase.initializeApp()` without adding or importing `firebase_core`.
- Fix configuration samples: `flutter-melos` had a stray `user-invocable: true` in both `pubspec.yaml`
  examples, and `flutter-google-fonts` registered `google_fonts/` for files placed in
  `assets/google_fonts/`, which stops the build.
- Fix samples that ran but did the wrong thing: `flutter-in-app-purchase` bought its own example
  subscriptions as consumables; `flutter-local-notifications` left out the Android receivers, so
  scheduled notifications never appeared, and never set the local time zone, so a daily 9:00 fired at
  9:00 UTC; the `flutter-talker` observer sent no `Exception` to Crashlytics; the Crashlytics and
  Performance debug-mode samples crashed before `runApp`; the `flutter-riverpod` fetch sample
  returned a `List<dynamic>`.
- Fix wrong advice: `flutter-admob` named a method that does not exist (`addTestDeviceIds()`), and
  `flutter-package-info` said web is not supported.
- `README.md`: the feedback links led to a missing page, and the text promised a weekly automatic
  version check that has never run in this repository. The links work and the text says to run the
  script by hand.
- `README.md`: part of it was in Korean, and it did not say what happens after installing, how to use a
  skill, or what paused development means for someone who has the plugin. It is all in English, answers
  those, and says that some samples are behind the current packages.
- `CONTRIBUTING.md`, `METRICS.md`, the skill template, the issue templates, the workflow, and
  `update-flutter-skills` were wholly or partly in Korean, and are now in English. `CONTRIBUTING.md`
  asked for skills to be written in Korean; it asks for English. It also said the `triggers` list starts
  a skill, but Claude Code goes by the `description`.
- `METRICS.md`: it called the issue templates "currently implemented", but GitHub does not read them from
  this directory, and its thresholds use a pub.dev popularity score that is no longer shown. It now says
  so.
- `update-flutter-skills`: its `check` action compared the version of the skill with the version of the
  package, which are unrelated numbers. It now looks for samples that use APIs the package's changelog
  lists as removed or renamed, and says to run it in a clone of the repository.
- `help`: say that samples can be behind the current packages, and how to name a guide directly.
- `flutter-local-notifications`: the scheduling sample set the time zone to Seoul, so a copied 9:00
  notification fired at 9:00 in Seoul wherever the user was. It now reads the zone from the device.
- `flutter-melos`: the sample pinned melos 6, which stops with "Found no melos.yaml file" because it does
  not read the `melos:` section of `pubspec.yaml` that the sample uses. It pins melos 7, and no longer
  lists `melos.yaml`, which melos 7 dropped.
- `flutter-google-fonts` listed Pretendard, which is not in Google Fonts; `flutter-fvm` ignored only
  `.fvm/flutter_sdk` although it says to ignore all of `.fvm/`; `flutter-firebase-analytics` samples
  logged revenue in Korean won.
- `new-skill.py`: it accepted any name, so `../../evil` made a folder outside the plugin and `--help` a
  skill called `--help`. A name that is not kebab-case, or that is not a pub.dev package name, now stops the
  run. A new skill's changelog carries the date it was made, not 2026-03-01.
- `flutter-melos`: the two `pubspec.yaml` samples were not valid YAML, because `{project}` was left in them
  as a placeholder. They use `my_project`, the name the sample already had.
- `CONTRIBUTING.md`: its steps for a new skill left the repository's tests failing. It now lists the places
  that give the number of skills, and both test commands.
- `CONTRIBUTING.md`: it asked for descriptions of 50 characters or fewer, which 7 guides did not meet; the
  limit is 70. `update-flutter-skills` said to raise a skill's version and `CONTRIBUTING.md` said not to;
  both now say to leave it and to add a line to `CHANGELOG.md`.
- Bring samples that no longer compile in line with the packages `flutter pub add` installs today. Read
  against their documentation, not compiled:
  - `flutter-go-router` (go_router 18.2.1, go_router_builder 4.5.5): the route classes lacked the generated
    mixin, so `go()` and `push()` stopped with an error.
  - `flutter-local-notifications`, `flutter-firebase-messaging` (flutter_local_notifications 23.2.0,
    firebase_messaging 17.2.0): `show`, `zonedSchedule`, `initialize` and `cancel` take named arguments. The
    Android settings without which the build fails were missing, and so was the request for the permissions.
  - `flutter-riverpod`, `flutter-connectivity`, `flutter-firebase-crashlytics` (flutter_riverpod 3.5.0,
    connectivity_plus 7.3.2, firebase_crashlytics 6.2.0): `valueOrNull` is gone, and a `ProviderObserver`
    gets one context argument.
  - `flutter-freezed` (freezed 4.0.3): a field of an `@unfreezed` class cannot be marked `final`.
  - `flutter-quill` (flutter_quill 11.6.0): `configurations` is `config`, read-only mode moved to the
    controller, and the localization delegate was missing.
  - `flutter-secure-storage` (flutter_secure_storage 11.2.0): `encryptedSharedPreferences` is gone, and Android
    needs `compileSdk` 37. The guide says how to update an app without losing what users have stored.
  - `flutter-pinput` (pinput 7.0.0, smart_auth 4.0.1): reading the SMS code on Android works another way.
  - `flutter-share` (share_plus 13.3.1): `Share.shareWithResult` is gone; all samples use `SharePlus`.
- `flutter-hive`: `hive_generator` cannot be installed next to today's freezed, riverpod_generator or
  json_serializable. The guide uses Hive CE, the maintained continuation (hive_ce 2.26.2).
- `flutter-go-router`, `flutter-google-fonts`, `flutter-pinput`, `flutter-talker`: say which version to install in an
  app that still imports `package:flutter/material.dart`. The newest ones need the `material_ui` package that
  Flutter 3.50 projects use (google_fonts 9.0.0, talker_flutter 5.4.1). The test guides import it too, because
  `find.byType(ElevatedButton)` finds nothing when test and app use different libraries.
- `flutter-webview` (webview_flutter 4.14.1): the setup lowered the app's minimum Android version to 19, which
  stops the build. No setup is needed.
- `flutter-in-app-purchase` (in_app_purchase 3.3.2): the sample completed a purchase while the server was still
  checking it. `flutter-admob` (google_mobile_ads 9.3.0): a banner that failed to load stayed on the page.
- Firebase guides (firebase_core 5.3.0): `initializeApp` passes the options that `flutterfire configure` writes;
  without them it fails on the web and on Windows.
- `flutter-geolocator` (geolocator 14.2.0), `flutter-melos` (melos 8.11.1) and `flutter-fvm` (fvm 4.4.0): replace a
  deprecated parameter and an outdated iOS key, old version numbers, and a Homebrew address that has moved.
- Checked and unchanged: firebase_analytics 13.2.0, firebase_performance 0.12.3, cached_network_image 4.1.2,
  shimmer 4.0.0, flutter_svg 2.6.0, image_picker 1.2.4, package_info_plus 10.2.2, quick_actions 1.1.1,
  flutter_screenutil 5.9.3.
- `README.md`, `help`: say when the samples were last checked, and what a project made with Flutter 3.50 or later
  does differently.
- Remove `flutter-cask/.github/`: GitHub reads workflows and issue templates only from the root of a repository,
  so these never ran or appeared. `README.md` and `METRICS.md` no longer point to them.
- `scripts/check-skill-versions.py` looks up `hive_ce` for the Hive guide.

## [1.3.0] — 2026-07-12

### Added
- Codex plugin manifest and Codex marketplace installation instructions for all 32 package guides
- Host-neutral help and README language shared by Claude Code and Codex

---

## [1.2.6] — 2026-07-12

### Fixed
- `.github/workflows/check-skill-versions.yml`: script call and PR-trigger path pointed at deleted `scripts/check-skill-versions.sh`; now call `python3 scripts/check-skill-versions.py` (the CI job was broken since the 1.2.1 Python migration)
- `CONTRIBUTING.md`: stale "35 skills" count corrected to 34 (32 package skills + `help` + `update-flutter-skills`)
- `CONTRIBUTING.md`: replaced two vague "if needed" phrases with explicit conditions
- `CONTRIBUTING.md`: SKILL.md structure section now links to `scaffold/template/SKILL.md` as the canonical template instead of duplicating it in prose
- `README.md`: skills table now lists the `help` skill under Meta (previously undocumented)
- `METRICS.md`: removed the "Action items" checkbox list (status tracker embedded in doc body); action items now tracked in GitHub Issues

---

## [1.2.5] — 2026-03-20

### Fixed
- `help`: sync metadata version from "1.0.0" to "1.1.0"

---

## [1.2.4] — 2026-03-20

### Added
- `user-invocable: true` frontmatter to all 34 skills for explicit /command invocation

---

## [1.2.3] — 2026-03-20

### Fixed
- `update-flutter-skills`: metadata `type: composite` → `type: unit` (no sub-skill invocations)

---

## [1.2.2] — 2026-03-18

### Fixed
- Move `skills/template/` to `scaffold/template/` so unfilled placeholder is not loaded as an active skill
- Fix help skill description and body: "33 packages" → "32 packages"
- Translate all 35 SKILL.md changelog entries from Korean to English (now "Initial release")

---

## [1.2.1] — 2026-03-18

### Fixed
- **Cross-platform scripts**: replaced `check-skill-versions.sh` and `new-skill.sh` with Python equivalents for Windows/macOS/Linux compatibility

---

## [1.2.0] — 2026-03-07

### Improved
- `README.md`: added skill effectiveness metrics guidance and feedback mechanism
- `README.md`: added automated version staleness detection via CI guidance
- `update-flutter-skills/SKILL.md`: standardized reference documentation depth criteria
- Added `## Changelog` section to all 34 skill SKILL.md files for per-skill change tracking

---

## [1.0.0] - 2026-03-01

### Added
- Initial release with 33 Flutter package guide skills
- State management: flutter-riverpod
- Routing: flutter-go-router
- Firebase: analytics, crashlytics, messaging, performance
- Storage: flutter-hive, flutter-secure-storage
- UI: screenutil, shimmer, svg, google-fonts, pinput, quill
- Media: image-picker, cached-image, webview
- Notifications: flutter-local-notifications
- Location: flutter-geolocator
- Device: package-info, connectivity, quick-actions, share
- Monetization: admob, in-app-purchase
- Testing: unit, widget, integration
- Data: flutter-freezed
- Infra: flutter-fvm, flutter-melos, flutter-talker
- Meta: update-flutter-skills skill
