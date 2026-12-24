import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'screens.dart';

part 'outside_shell.g.dart';

// <<skills/flutter-go-router/references/shell-route.md > Routes Outside the Shell #1 | { ... } -> {}>>

class FeedRoute extends GoRouteData with $FeedRoute {
  const FeedRoute();

  @override
  Widget build(BuildContext context, GoRouterState state) => const HomeScreen();
}

class ProfileRoute extends GoRouteData with $ProfileRoute {
  const ProfileRoute();

  @override
  Widget build(BuildContext context, GoRouterState state) => const HomeScreen();
}
