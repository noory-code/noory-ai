import 'dart:convert';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import 'messaging_permission.dart' show updateFidOnServer;

void handleNotificationTap(RemoteMessage message) {}
void handleTap(RemoteMessage message) {}
void navigateToChat(String chatId) {}

// <<skills/flutter-firebase-messaging/SKILL.md > Setting Up Message Handlers #1>>

// <<skills/flutter-firebase-messaging/SKILL.md > Display Foreground Notification #1>>

Future<void> topics() async {
  // <<skills/flutter-firebase-messaging/SKILL.md > Topic Subscription #1>>
}

void dataMessages() {
  // <<skills/flutter-firebase-messaging/SKILL.md > Handling Data Messages #1>>
}

// <<skills/flutter-firebase-messaging/references/fcm-service.md > FCM Full Initialization Example #1>>
