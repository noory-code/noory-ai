---
name: help
user-invocable: true
description: Explain what flutter-cask is and list all 32 available Flutter package guide skills.
metadata:
  version: "1.1.0"
  category: meta
  type: reference
  style: guide
  triggers: [what is flutter-cask, flutter-cask help, flutter-cask skills, flutter package guide, flutter-cask 뭐야, flutter-cask 사용법, flutter 패키지 목록, flutter-cask 도움말]
  uses: []
---

# flutter-cask Help

> Flutter package guide skills for 32 packages and tools.

## Overview

flutter-cask gives the active Claude Code or Codex session immediate access to usage patterns, best practices, and code examples for common Flutter packages. Each skill is a curated reference — mention the package name or use case and the active agent will apply the right patterns.

Development is paused. The samples were last compared with the packages' documentation in December 2026, so
one can be behind the version that `flutter pub add` installs; if it does not compile, check the package's
changelog on pub.dev.

Projects made with Flutter 3.50 or later import Material widgets from `package:material_ui/material_ui.dart`,
older ones from `package:flutter/material.dart`. Use the one the project uses, never both: they are separate
classes, and a guide says so where a package accepts only one.

## Skills by Category

| Category | Skills |
|----------|--------|
| **State Management** | `flutter-riverpod` |
| **Routing** | `flutter-go-router` |
| **Firebase** | `flutter-firebase-analytics`, `flutter-firebase-crashlytics`, `flutter-firebase-messaging`, `flutter-firebase-performance` |
| **Storage** | `flutter-hive`, `flutter-secure-storage` |
| **UI** | `flutter-screenutil`, `flutter-shimmer`, `flutter-svg`, `flutter-google-fonts`, `flutter-pinput`, `flutter-quill` |
| **Media** | `flutter-image-picker`, `flutter-cached-image`, `flutter-webview` |
| **Notifications** | `flutter-local-notifications` |
| **Location** | `flutter-geolocator` |
| **Device** | `flutter-package-info`, `flutter-connectivity`, `flutter-quick-actions`, `flutter-share` |
| **Monetization** | `flutter-admob`, `flutter-in-app-purchase` |
| **Testing** | `flutter-test-unit`, `flutter-test-widget`, `flutter-test-integration` |
| **Data** | `flutter-freezed` |
| **Infra** | `flutter-fvm`, `flutter-melos`, `flutter-talker` |
| **Meta** | `update-flutter-skills` |

## Quick Start

Describe what you need. You do not have to name a skill:

> Set up Riverpod for state management in this Flutter project.

> Add Firebase push notifications to this app.

> Write a unit test for the UserRepository class.

> How do I use go_router for deep linking?

To use a specific guide, name it. In Claude Code, type `/flutter-cask:<skill-name>`, for example
`/flutter-cask:flutter-riverpod`. In Codex, type `$` and choose the skill from the list.

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
