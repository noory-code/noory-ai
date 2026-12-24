---
name: flutter-local-notifications
user-invocable: true
description: Local push notifications (scheduled, repeating, custom)
metadata:
  version: "1.1.0"
  category: flutter-lib
  type: unit
  style: guide
  triggers: [flutter_local_notifications, local notification, scheduled notification, notification]
---

# Flutter Local Notifications

Local push notifications with support for scheduling, repeating, and action buttons.

---

## Installation

```bash
flutter pub add flutter_local_notifications
flutter pub add timezone  # for scheduled notifications
flutter pub add flutter_timezone  # for the device's time zone
```

## Platform Setup

### iOS (ios/Runner/AppDelegate.swift)

Inside `application(_:didFinishLaunchingWithOptions:)`:

```swift
UNUserNotificationCenter.current().delegate = self as? UNUserNotificationCenterDelegate
```

### Android (android/app/build.gradle.kts)

Without these the Android build fails, even if you schedule nothing:

```kotlin
android {
    compileSdk = 37
    compileOptions {
        isCoreLibraryDesugaringEnabled = true
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

dependencies {
    coreLibraryDesugaring("com.android.tools:desugar_jdk_libs:2.1.4")
}
```

### Android (android/app/src/main/AndroidManifest.xml)

```xml
<uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED"/>
<uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM"/>
<uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>

<!-- inside <application>: without these, scheduled notifications never appear -->
<receiver android:exported="false" android:name="com.dexterous.flutterlocalnotifications.ScheduledNotificationReceiver" />
<receiver android:exported="false" android:name="com.dexterous.flutterlocalnotifications.ScheduledNotificationBootReceiver">
  <intent-filter>
    <action android:name="android.intent.action.BOOT_COMPLETED"/>
    <action android:name="android.intent.action.MY_PACKAGE_REPLACED"/>
    <action android:name="android.intent.action.QUICKBOOT_POWERON"/>
    <action android:name="com.htc.intent.action.QUICKBOOT_POWERON"/>
  </intent-filter>
</receiver>
```

---

## Quick Reference

### Initialization

```dart
import 'package:flutter_local_notifications/flutter_local_notifications.dart';

final notifications = FlutterLocalNotificationsPlugin();

Future<void> initNotifications() async {
  const androidSettings = AndroidInitializationSettings('@mipmap/ic_launcher');
  const iosSettings = DarwinInitializationSettings(
    requestAlertPermission: true,
    requestBadgePermission: true,
    requestSoundPermission: true,
  );

  await notifications.initialize(
    settings: InitializationSettings(android: androidSettings, iOS: iosSettings),
    onDidReceiveNotificationResponse: (response) {
      // handle notification tap
      final payload = response.payload;
      if (payload != null) handleNotificationTap(payload);
    },
  );
}
```

### Immediate Notification

```dart
Future<void> showNotification({
  required int id,
  required String title,
  required String body,
  String? payload,
}) async {
  const androidDetails = AndroidNotificationDetails(
    'default_channel',
    'Default Notifications',
    importance: Importance.high,
    priority: Priority.high,
  );
  const iosDetails = DarwinNotificationDetails();

  await notifications.show(
    id: id,
    title: title,
    body: body,
    notificationDetails: NotificationDetails(android: androidDetails, iOS: iosDetails),
    payload: payload,
  );
}
```

### Scheduled Notification

```dart
import 'package:timezone/timezone.dart' as tz;
import 'package:timezone/data/latest.dart' as tz;
import 'package:flutter_timezone/flutter_timezone.dart';

// call once at startup, before scheduling
Future<void> initializeTimeZone() async {
  tz.initializeTimeZones();
  // tz.local is UTC until it is set: "9:00 every day" would fire at 9:00 UTC
  final deviceZone = await FlutterTimezone.getLocalTimezone();  // flutter_timezone 5
  tz.setLocalLocation(tz.getLocation(deviceZone.identifier));
}

Future<void> scheduleNotification({
  required int id,
  required String title,
  required String body,
  required DateTime scheduledTime,
}) async {
  await notifications.zonedSchedule(
    id: id,
    title: title,
    body: body,
    scheduledDate: tz.TZDateTime.from(scheduledTime, tz.local),
    notificationDetails: NotificationDetails(
      android: AndroidNotificationDetails('scheduled', 'Scheduled Notifications'),
      iOS: DarwinNotificationDetails(),
    ),
    androidScheduleMode: AndroidScheduleMode.exactAllowWhileIdle,
  );
}
```

### Repeating Notification

```dart
// every day at a specific time
await notifications.zonedSchedule(
  id: id,
  title: title,
  body: body,
  scheduledDate: _nextInstanceOfTime(hour: 9, minute: 0),
  notificationDetails: notificationDetails,
  androidScheduleMode: AndroidScheduleMode.exactAllowWhileIdle,
  matchDateTimeComponents: DateTimeComponents.time,  // repeat daily
);

tz.TZDateTime _nextInstanceOfTime({required int hour, required int minute}) {
  final now = tz.TZDateTime.now(tz.local);
  var scheduled = tz.TZDateTime(tz.local, now.year, now.month, now.day, hour, minute);
  if (scheduled.isBefore(now)) {
    scheduled = scheduled.add(Duration(days: 1));
  }
  return scheduled;
}
```

### Cancel Notifications

```dart
// cancel a specific notification
await notifications.cancel(id: id);

// cancel all notifications
await notifications.cancelAll();
```

### Request Permission

```dart
// Android 13+: ask to show notifications; Android 14+: ask for exact alarms before the first
// exactAllowWhileIdle schedule, which throws without it
Future<void> requestAndroidPermissions() async {
  final android = notifications
      .resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>();
  await android?.requestNotificationsPermission();
  await android?.requestExactAlarmsPermission();
}

// iOS
Future<bool> requestPermission() async {
  final result = await notifications
      .resolvePlatformSpecificImplementation<IOSFlutterLocalNotificationsPlugin>()
      ?.requestPermissions(alert: true, badge: true, sound: true);
  return result ?? false;
}
```

---

## Common Issues

| Issue | Fix |
|------|------|
| iOS permission denied | Call requestPermissions, then guide the user to Settings |
| Android 13+ | Must request the POST_NOTIFICATIONS permission at runtime |
| Schedule not working | Initialize timezone data and check SCHEDULE_EXACT_ALARM permission |
| Notification disappears after reboot | Add RECEIVE_BOOT_COMPLETED + BroadcastReceiver |
| Not working in background | Use a foreground service or WorkManager integration |

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
