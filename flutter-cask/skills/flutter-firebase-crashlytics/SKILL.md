---
name: flutter-firebase-crashlytics
user-invocable: true
description: Firebase Crashlytics crash reporting
metadata:
  version: "1.1.0"
  category: flutter-firebase
  type: unit
  style: guide
  triggers: [firebase_crashlytics, crashlytics, crash report, error tracking, app crash]
---

# Flutter Firebase Crashlytics

Automatic crash collection and reporting. Essential for tracking down the root cause of errors.

---

## Installation

```bash
flutter pub add firebase_core
flutter pub add firebase_crashlytics
```

## Prerequisites

- Firebase project configured
- `flutterfire configure` has been run

---

## Quick Reference

### Initialization

```dart
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_crashlytics/firebase_crashlytics.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'firebase_options.dart';  // made by `flutterfire configure`

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);

  // auto-collect Flutter errors
  FlutterError.onError = FirebaseCrashlytics.instance.recordFlutterError;

  // collect async errors
  PlatformDispatcher.instance.onError = (error, stack) {
    FirebaseCrashlytics.instance.recordError(error, stack, fatal: true);
    return true;
  };

  runApp(MyApp());
}
```

### Manual Error Reporting

```dart
try {
  await riskyOperation();
} catch (e, stack) {
  await FirebaseCrashlytics.instance.recordError(
    e,
    stack,
    reason: 'riskyOperation failed',
    fatal: false,
  );
}
```

### Adding User Information

```dart
// user identification
await FirebaseCrashlytics.instance.setUserIdentifier('user_123');

// custom keys
await FirebaseCrashlytics.instance.setCustomKey('role', 'admin');
await FirebaseCrashlytics.instance.setCustomKey('screen', 'checkout');

// log message (sent along with the crash report)
FirebaseCrashlytics.instance.log('Payment process started');
```

### Test Crash

```dart
// force a crash for testing (development only)
FirebaseCrashlytics.instance.crash();
```

### Disable Collection in Debug Mode

```dart
void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);

  // disable in debug mode; the setting is kept on the device, so a release build must turn it on again
  await FirebaseCrashlytics.instance.setCrashlyticsCollectionEnabled(!kDebugMode);

  runApp(MyApp());
}
```

### Riverpod ErrorLogger

```dart
base class CrashlyticsObserver extends ProviderObserver {
  @override
  void providerDidFail(
    ProviderObserverContext context,
    Object error,
    StackTrace stackTrace,
  ) {
    FirebaseCrashlytics.instance.recordError(
      error,
      stackTrace,
      reason: 'Provider: ${context.provider.name ?? context.provider.runtimeType}',
    );
  }
}

// main.dart
runApp(
  ProviderScope(
    observers: [CrashlyticsObserver()],
    child: MyApp(),
  ),
);
```

### Full Initialization Example

```dart
Future<void> initCrashlytics() async {
  final crashlytics = FirebaseCrashlytics.instance;

  await crashlytics.setCrashlyticsCollectionEnabled(!kDebugMode);
  if (kDebugMode) return;

  FlutterError.onError = crashlytics.recordFlutterError;

  PlatformDispatcher.instance.onError = (error, stack) {
    crashlytics.recordError(error, stack, fatal: true);
    return true;
  };
}
```

---

## Common Issues

| Issue | Fix |
|------|------|
| Report not visible | Reports are sent after an app restart; wait a few minutes |
| No dSYM (iOS) | Verify that automatic dSYM upload runs after Archive |
| Obfuscation not resolved | Upload the ProGuard mapping file |
| Too many reports | Deduplicate and classify only fatal crashes |

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
