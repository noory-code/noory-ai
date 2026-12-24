import 'package:firebase_analytics/firebase_analytics.dart';
import 'package:go_router/go_router.dart';
import 'analytics_main.dart' show analytics;

Future<void> screenView() async {
  // <<skills/flutter-firebase-analytics/SKILL.md > Screen View Tracking #1 | until // integrate>>
}

List<GoRouter> observedRouters() => [
  // <<skills/flutter-firebase-analytics/SKILL.md > Screen View Tracking #1 | from // integrate | list>>
];

Future<void> customEvents() async {
  // <<skills/flutter-firebase-analytics/SKILL.md > Custom Events #1>>
}

Future<void> shopEvents() async {
  // <<skills/flutter-firebase-analytics/SKILL.md > E-commerce Events #1>>
}

Future<void> userProperties() async {
  // <<skills/flutter-firebase-analytics/SKILL.md > User Properties #1>>
}

// <<skills/flutter-firebase-analytics/SKILL.md > Analytics Service Class #1>>
