---
name: flutter-firebase-messaging
user-invocable: true
description: Firebase Cloud Messaging (FCM) push notifications
metadata:
  version: "1.1.0"
  category: flutter-firebase
  type: unit
  style: guide
  triggers: [firebase_messaging, FCM, push notification, remote notification]
---

# Flutter Firebase Messaging

Receive remote push notifications via Firebase Cloud Messaging.

---

## Installation

```bash
flutter pub add firebase_core
flutter pub add firebase_messaging
flutter pub add flutter_local_notifications  # for foreground notification display
```

## Prerequisites

- Firebase project configured
- `flutterfire configure` has been run
- iOS: APNs certificate or key registered in Firebase
- iOS, if `ios/Runner/` has a `SceneDelegate.swift`: call
  `FLTFirebaseMessagingPlugin.configureNotificationCenterDelegate()` in `AppDelegate.swift`, inside
  `application(_:didFinishLaunchingWithOptions:)` before `super`, and add `import firebase_messaging` at
  the top of that file

Turn on registration by Firebase Installation ID (FID), which `register()` below needs. In
`android/app/src/main/AndroidManifest.xml`, inside `<application>`:

```xml
<meta-data
    android:name="firebase_messaging_installation_id_enabled"
    android:value="true" />
```

In `ios/Runner/Info.plist`:

```xml
<key>FirebaseMessagingInstallationIdEnabled</key>
<true/>
```

> The FID replaces the FCM token: `getToken()` and `onTokenRefresh` are deprecated, and fail with these settings.
> Your server sends to it in the `fid` field, not `token`. For an app that already uses tokens, see
> [Firebase's migration guide](https://firebase.google.com/docs/cloud-messaging/migrate/tokens-to-fids).

---

## Quick Reference

### Initialization and Permissions

```dart
import 'package:firebase_messaging/firebase_messaging.dart';

Future<void> initFCM() async {
  final messaging = FirebaseMessaging.instance;

  // request permissions
  final settings = await messaging.requestPermission(
    alert: true,
    badge: true,
    sound: true,
  );

  if (settings.authorizationStatus == AuthorizationStatus.authorized) {
    print('Notification permission granted');
  }

  // the FID your server sends to; listen before calling register()
  messaging.onRegistered.listen((fid) {
    updateFidOnServer(fid);
  });
  await messaging.register();  // on the web, pass vapidKey
}
```

### Setting Up Message Handlers

```dart
void setupMessageHandlers() {
  // foreground message
  FirebaseMessaging.onMessage.listen((message) {
    print('Foreground message: ${message.notification?.title}');
    // display as local notification
    showLocalNotification(message);
  });

  // notification tap from background
  FirebaseMessaging.onMessageOpenedApp.listen((message) {
    print('App opened via notification tap');
    handleNotificationTap(message);
  });
}

// launched via notification tap while the app was terminated
Future<void> checkInitialMessage() async {
  final message = await FirebaseMessaging.instance.getInitialMessage();
  if (message != null) {
    handleNotificationTap(message);
  }
}
```

### Background Handler

```dart
// main.dart (must be a top-level function)
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/widgets.dart';
import 'firebase_options.dart';  // made by `flutterfire configure`

@pragma('vm:entry-point')
Future<void> _firebaseMessagingBackgroundHandler(RemoteMessage message) async {
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  print('Background message: ${message.messageId}');
}

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  FirebaseMessaging.onBackgroundMessage(_firebaseMessagingBackgroundHandler);
  runApp(MyApp());
}
```

### Display Foreground Notification

```dart
Future<void> showLocalNotification(RemoteMessage message) async {
  final notification = message.notification;
  if (notification == null) return;

  // set up flutter_local_notifications first: see the flutter-local-notifications guide
  await FlutterLocalNotificationsPlugin().show(
    id: notification.hashCode,
    title: notification.title,
    body: notification.body,
    notificationDetails: NotificationDetails(
      android: AndroidNotificationDetails(
        'fcm_channel',
        'FCM Notifications',
        importance: Importance.high,
      ),
      iOS: DarwinNotificationDetails(),
    ),
    payload: jsonEncode(message.data),
  );
}
```

### Topic Subscription

```dart
// subscribe to topic
await FirebaseMessaging.instance.subscribeToTopic('news');

// unsubscribe from topic
await FirebaseMessaging.instance.unsubscribeFromTopic('news');
```

### Handling Data Messages

```dart
FirebaseMessaging.onMessage.listen((message) {
  // notification field (notification message)
  final notification = message.notification;

  // data field (data message)
  final data = message.data;

  if (data['type'] == 'chat') {
    // handle chat message
    navigateToChat(data['chatId']);
  }
});
```

### Full Initialization Example

See [references/fcm-service.md](references/fcm-service.md)

---

## Common Issues

| Issue | Fix |
|------|------|
| No notification on iOS | Check that the APNs key/certificate is registered in Firebase |
| Not showing in foreground | Display using flutter_local_notifications |
| No FID arrives | Check the two settings under Prerequisites; on iOS, test on a real device |
| Background handler not called | Must be a top-level function with @pragma('vm:entry-point') |
| Data-only message | No system notification appears without a notification field |

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
