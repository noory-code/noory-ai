import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'screens.dart';

part 'tab_bar.g.dart';

// <<skills/flutter-go-router/SKILL.md > ShellRoute (BottomNav) #1 | [...] -> tabs>>

class HomeRoute extends GoRouteData with $HomeRoute {
  const HomeRoute();

  @override
  Widget build(BuildContext context, GoRouterState state) => const HomeScreen();
}

class SearchRoute extends GoRouteData with $SearchRoute {
  const SearchRoute();

  @override
  Widget build(BuildContext context, GoRouterState state) => const SearchScreen();
}
