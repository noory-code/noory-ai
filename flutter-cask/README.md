# flutter-cask

> **Development paused.** No new features or releases are planned; the last feature work
> landed in March 2026. Existing installs keep working, and the code stays in this repository.

> Flutter package guide skills for Claude Code and Codex — 32 packages, zero setup

Curated reference skills for Flutter development. Each skill gives the active Claude Code or Codex session immediate access to usage patterns, best practices, and code examples for common Flutter packages.

## Skills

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

## Installation

### Claude Code

```
/plugin marketplace add noory-code/noory-ai
/plugin install flutter-cask
```

### Codex

```text
codex plugin marketplace add noory-code/noory-ai
codex plugin add flutter-cask@noory-ai
```

## Maintenance

### 버전 체크

자동으로 실행되는 버전 체크는 없습니다. `flutter-cask/.github/workflows/`는 저장소 루트의
`.github/workflows/`가 아니므로 GitHub Actions가 실행하지 않습니다. 직접 실행하세요:

```bash
python3 scripts/check-skill-versions.py
```

pub.dev의 최신 패키지 버전을 표로 만들어 `version-report.md`에 저장합니다. 스킬에는 패키지 버전이
기록되어 있지 않아 `Documented` 열은 스킬 자체의 버전이며, 모든 스킬이 `needs update`로 표시됩니다.

## Feedback

이 프로젝트를 개선하는 데 도움을 주세요:

- **스킬 사용 피드백**: 어떤 스킬이 유용했는지 [알려주세요](https://github.com/noory-code/noory-ai/issues/new)
- **새 스킬 요청**: 추가되었으면 하는 패키지가 있나요? [요청하기](https://github.com/noory-code/noory-ai/issues/new)

여러분의 피드백은 어떤 스킬에 집중해야 할지, 어떤 카테고리를 확장해야 할지 결정하는 데 도움이 됩니다. 자세한 내용은 [METRICS.md](METRICS.md)를 참고하세요.
