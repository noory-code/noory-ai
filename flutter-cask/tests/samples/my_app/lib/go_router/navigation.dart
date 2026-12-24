import 'package:flutter/widgets.dart';
import 'package:go_router/go_router.dart';
import 'router.dart';
import 'screens.dart';

void navigate(BuildContext context) {
  // <<skills/flutter-go-router/SKILL.md > Navigation #1>>
}

void goPushReplace(BuildContext context) {
  // <<skills/flutter-go-router/references/navigation.md > go vs push vs replace #1>>
}

void goBack(BuildContext context, Object result) {
  // <<skills/flutter-go-router/references/navigation.md > Back Navigation #1>>
}

void currentPath(BuildContext context) {
  // <<skills/flutter-go-router/references/navigation.md > Check Current Path #1>>
}

GoRouter redirectingRouter() {
  // <<skills/flutter-go-router/references/navigation.md > Redirect #1>>
  return router;
}

GoRouter refreshingRouter() {
  // <<skills/flutter-go-router/references/navigation.md > Refresh (Detect State Changes) #1 | { ... } -> => null>>
  return router;
}

GoRouter routerWithErrorPage() {
  // <<skills/flutter-go-router/references/navigation.md > Error Page #1>>
  return router;
}
