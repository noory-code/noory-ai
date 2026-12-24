import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:my_app/notifications/notifications.dart';
import 'package:my_app/notifications/schedule.dart';
import 'package:timezone/timezone.dart' as tz;

void main() {
  final messenger = TestWidgetsFlutterBinding.ensureInitialized().defaultBinaryMessenger;

  for (final (platform, register) in [
    (TargetPlatform.android, AndroidFlutterLocalNotificationsPlugin.registerWith),
    (TargetPlatform.iOS, IOSFlutterLocalNotificationsPlugin.registerWith),
  ]) {
    test('every call on ${platform.name}', () async {
      debugDefaultTargetPlatformOverride = platform;
      addTearDown(() => debugDefaultTargetPlatformOverride = null);
      register();
      final calls = <String>[];
      messenger.setMockMethodCallHandler(
        const MethodChannel('dexterous.com/flutter/local_notifications'),
        (call) async {
          calls.add(call.method);
          return call.method.startsWith(RegExp('initialize|request')) ? true : null;
        },
      );
      messenger.setMockMethodCallHandler(
        const MethodChannel('flutter_timezone'),
        (call) async => {'identifier': 'America/Sao_Paulo'},
      );

      await initNotifications();
      await initializeTimeZone();
      expect(tz.local.name, 'America/Sao_Paulo');
      await requestAndroidPermissions();
      await requestPermission();
      await showNotification(id: 1, title: 'title', body: 'body');
      final soon = DateTime.now().add(const Duration(minutes: 1));
      await scheduleNotification(id: 2, title: 'title', body: 'body', scheduledTime: soon);
      const details = NotificationDetails(android: AndroidNotificationDetails('daily', 'Daily'));
      await repeatDaily(3, 'title', 'body', details);
      await cancelNotifications(1);
      expect(calls, containsAllInOrder(['initialize', 'show', 'zonedSchedule', 'zonedSchedule', 'cancel']));
    });
  }
}
