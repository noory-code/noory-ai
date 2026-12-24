import 'package:hive_ce_flutter/hive_ce_flutter.dart';
import 'package:material_ui/material_ui.dart';
import 'user.dart';

Future<String> keyValue() async {
  // <<skills/flutter-hive/SKILL.md > Simple Key-Value Storage #1>>
  return theme;
}

List<User> typedBox() {
  // <<skills/flutter-hive/SKILL.md > Using a Typed Box #1>>
  return allUsers;
}

// <<skills/flutter-hive/SKILL.md > Encrypted Box #1 | until // open an>>

Future<void> encryptedBox() async {
  // <<skills/flutter-hive/SKILL.md > Encrypted Box #1 | from // open an>>
}

Future<void> lazyBox() async {
  // <<skills/flutter-hive/SKILL.md > LazyBox (Large Data) #1>>
}

List<Widget> listeningWidgets() => [
  // <<skills/flutter-hive/SKILL.md > ValueListenableBuilder #1 | list>>
];
