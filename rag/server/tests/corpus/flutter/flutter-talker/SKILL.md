---
name: flutter-talker
user-invocable: true
description: Structured logging and debug console
metadata:
  version: "1.1.0"
  category: flutter-lib
  type: unit
  style: guide
  triggers: [talker, talker_flutter, logging, logger, debug, log]
---

# Flutter Talker

A structured logging library with a color console, error tracking, and an in-app log viewer.

---

## Installation

```bash
flutter pub add talker
flutter pub add talker_flutter  # UI viewer
flutter pub add dio talker_dio_logger  # Dio interceptor (optional)
flutter pub add talker_riverpod_logger  # Riverpod observer (optional)
```

---

## Quick Reference

### Basic Usage

```dart
import 'package:talker/talker.dart';

final talker = Talker();

// log by level
talker.debug('Debug message');
talker.info('Info message');
talker.warning('Warning message');
talker.error('Error message');

// error with stack trace
try {
  throw Exception('Test error');
} catch (e, st) {
  talker.handle(e, st, 'Operation failed');
}
```

### Global Instance Setup

```dart
// talker_instance.dart
import 'package:talker/talker.dart';

final talker = Talker(
  settings: TalkerSettings(
    enabled: true,
    useHistory: true,
    maxHistoryItems: 1000,
    useConsoleLogs: true,
  ),
);

// usage
import 'talker_instance.dart';
talker.info('App started');
```

### Custom Log

```dart
class ApiLog extends TalkerLog {
  ApiLog(String message) : super(message);

  @override
  String get title => 'API';

  @override
  AnsiPen get pen => AnsiPen()..cyan();
}

// usage
talker.logCustom(ApiLog('GET /users - 200'));
```

### Dio Interceptor

```dart
import 'package:dio/dio.dart';
import 'package:talker_dio_logger/talker_dio_logger.dart';

final dio = Dio();
dio.interceptors.add(
  TalkerDioLogger(
    talker: talker,
    settings: TalkerDioLoggerSettings(
      printRequestHeaders: true,
      printResponseHeaders: true,
      printResponseMessage: true,
    ),
  ),
);
```

### Riverpod Observer

```dart
import 'package:talker_riverpod_logger/talker_riverpod_logger.dart';

runApp(
  ProviderScope(
    observers: [
      TalkerRiverpodObserver(
        talker: talker,
        settings: TalkerRiverpodLoggerSettings(
          printProviderAdded: true,
          printProviderUpdated: true,
          printProviderDisposed: true,
          printProviderFailed: true,
        ),
      ),
    ],
    child: MyApp(),
  ),
);
```

### UI Log Viewer

```dart
import 'package:talker_flutter/talker_flutter.dart';

// talker_flutter 5.4 uses material_ui: in an app that imports package:flutter/material.dart,
// install talker_flutter:'>=5.0.0 <5.4.0' instead
// navigate to the log viewer screen
Navigator.push(
  context,
  MaterialPageRoute(
    builder: (context) => TalkerScreen(talker: talker),
  ),
);

// or add it to a developer menu
ListTile(
  title: Text('View Logs'),
  onTap: () => Navigator.push(
    context,
    MaterialPageRoute(builder: (_) => TalkerScreen(talker: talker)),
  ),
)
```

### Production Settings

```dart
import 'package:flutter/foundation.dart';  // kReleaseMode
import 'package:talker/talker.dart';

final talker = Talker(
  settings: TalkerSettings(
    enabled: !kReleaseMode,       // disable in release
    useHistory: !kReleaseMode,
    useConsoleLogs: !kReleaseMode,
  ),
);
```

### Crashlytics Integration

Set up `firebase_core` and `firebase_crashlytics` first (see the `flutter-firebase-crashlytics` skill).

```dart
import 'package:firebase_crashlytics/firebase_crashlytics.dart';
import 'package:talker/talker.dart';

class CrashlyticsTalkerObserver extends TalkerObserver {
  @override
  void onError(TalkerError err) {
    FirebaseCrashlytics.instance.recordError(
      err.error,
      err.stackTrace,
      reason: err.message,
    );
  }

  @override
  void onException(TalkerException err) {
    FirebaseCrashlytics.instance.recordError(
      err.exception,
      err.stackTrace,
      reason: err.message,
    );
  }
}

final talker = Talker(
  observer: CrashlyticsTalkerObserver(),
);
```

---

## Common Issues

| Issue | Fix |
|------|------|
| Logs not showing | Check that settings.enabled is true |
| History memory usage | Limit maxHistoryItems and disable in release |
| Console color broken | Check ANSI support in the terminal |
| Logs exposed in release | Disable with a kReleaseMode check |

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
