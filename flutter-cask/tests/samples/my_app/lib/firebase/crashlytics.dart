import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_crashlytics/firebase_crashlytics.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../main.dart' show MyApp;
import 'firebase_options.dart';

Future<void> riskyOperation() async {}

Future<void> reportError() async {
  // <<skills/flutter-firebase-crashlytics/SKILL.md > Manual Error Reporting #1>>
}

Future<void> addUserInformation() async {
  // <<skills/flutter-firebase-crashlytics/SKILL.md > Adding User Information #1>>
}

void testCrash() {
  // <<skills/flutter-firebase-crashlytics/SKILL.md > Test Crash #1>>
}

// <<skills/flutter-firebase-crashlytics/SKILL.md > Disable Collection in Debug Mode #1>>

// <<skills/flutter-firebase-crashlytics/SKILL.md > Riverpod ErrorLogger #1 | until // main.dart>>

void runWithObserver() {
  // <<skills/flutter-firebase-crashlytics/SKILL.md > Riverpod ErrorLogger #1 | from // main.dart>>
}

// <<skills/flutter-firebase-crashlytics/SKILL.md > Full Initialization Example #1>>
