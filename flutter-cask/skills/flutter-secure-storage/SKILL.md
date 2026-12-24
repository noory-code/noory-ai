---
name: flutter-secure-storage
user-invocable: true
description: Encrypted key-value storage (tokens, secret keys)
metadata:
  version: "1.1.0"
  category: flutter-lib
  type: unit
  style: guide
  triggers: [secure storage, token storage, encrypted storage, keychain, keystore]
---

# Flutter Secure Storage

Encrypted storage backed by iOS Keychain and Android Keystore. Use it to store sensitive data.

---

## Installation

```bash
flutter pub add flutter_secure_storage
```

## Platform Setup

### Android (android/app/build.gradle.kts)

```kotlin
android {
    compileSdk = 37  // the plugin needs it; the default of Flutter 3.50 is 36
}
```

The minimum Android version is API 24, which is also Flutter's own minimum. iOS needs no setup.

> **Updating an app that has data stored with a version before 10:** release version 10 first
> (`flutter_secure_storage: ^10.0.0`), which moves the data to the new format. Version 11 cannot read the
> old one.

---

## Quick Reference

### Basic Usage

```dart
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

const storage = FlutterSecureStorage();

// write
await storage.write(key: 'access_token', value: 'abc123');
await storage.write(key: 'refresh_token', value: 'xyz789');

// read
final token = await storage.read(key: 'access_token');

// delete
await storage.delete(key: 'access_token');

// delete all
await storage.deleteAll();

// read all keys
final allKeys = await storage.readAll();
```

### Android Options

```dart
// the defaults encrypt with AES-GCM and a key in the Android Keystore;
// encryptedSharedPreferences no longer exists
const storage = FlutterSecureStorage(
  aOptions: AndroidOptions(
    storageNamespace: 'my_app',  // optional; changing it later hides the values saved before
  ),
);
```

### iOS Options

```dart
const storage = FlutterSecureStorage(
  iOptions: IOSOptions(
    // readable in the background after the first unlock; the default is `unlocked`.
    // first_unlock_this_device also keeps the values out of a move to a new device
    accessibility: KeychainAccessibility.first_unlock,
  ),
);
```

### Supabase Auth Token Storage Pattern

```dart
class SecureTokenStorage {
  static const _storage = FlutterSecureStorage();
  static const _accessTokenKey = 'supabase_access_token';
  static const _refreshTokenKey = 'supabase_refresh_token';

  static Future<void> saveTokens({
    required String accessToken,
    required String refreshToken,
  }) async {
    await Future.wait([
      _storage.write(key: _accessTokenKey, value: accessToken),
      _storage.write(key: _refreshTokenKey, value: refreshToken),
    ]);
  }

  static Future<({String? access, String? refresh})> getTokens() async {
    final results = await Future.wait([
      _storage.read(key: _accessTokenKey),
      _storage.read(key: _refreshTokenKey),
    ]);
    return (access: results[0], refresh: results[1]);
  }

  static Future<void> clearTokens() async {
    await Future.wait([
      _storage.delete(key: _accessTokenKey),
      _storage.delete(key: _refreshTokenKey),
    ]);
  }
}
```

### Check Key Existence

```dart
final hasToken = await storage.containsKey(key: 'access_token');

if (hasToken) {
  final token = await storage.read(key: 'access_token');
}
```

---

## Common Issues

| Issue | Fix |
|------|------|
| Android build fails with a `compileSdk` error | Set `compileSdk = 37` |
| Returns null | Returns null when the key does not exist; handle defaults explicitly |
| Old values after reinstalling on iOS | The Keychain outlives the app; call `deleteAll()` on the first start |
| Slow performance | Use Hive for large data; store tokens only in secure storage |
| Web | Values are kept encrypted in localStorage; works only on HTTPS or localhost |

---

## Security Tips

```dart
// 1. Store sensitive data only (tokens, API keys)
// 2. Use Hive + encryption for large data
// 3. Always call deleteAll() on logout
// 4. Also store the token expiry time

await storage.write(
  key: 'token_expiry',
  value: DateTime.now().add(Duration(hours: 1)).toIso8601String(),
);
```

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
