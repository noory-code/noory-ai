import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'package:talker/talker.dart';
import '../main.dart' show MyApp;
import 'talker_instance.dart';

void useGlobalInstance() {
  // <<skills/flutter-talker/SKILL.md > Global Instance Setup #1 | from // usage>>
}

// <<skills/flutter-talker/SKILL.md > Custom Log #1 | until // usage>>

void customLog() {
  // <<skills/flutter-talker/SKILL.md > Custom Log #1 | from // usage>>
}

Dio dioWithLogger() {
  // <<skills/flutter-talker/SKILL.md > Dio Interceptor #1>>
  return dio;
}

void riverpodObserver() {
  // <<skills/flutter-talker/SKILL.md > Riverpod Observer #1>>
}

void openLogViewer(BuildContext context) {
  // <<skills/flutter-talker/SKILL.md > UI Log Viewer #1 | until // or add>>
}

List<Widget> developerMenu(BuildContext context) => [
  // <<skills/flutter-talker/SKILL.md > UI Log Viewer #1 | from // or add | list>>
];
