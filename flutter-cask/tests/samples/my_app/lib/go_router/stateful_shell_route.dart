import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'screens.dart';

part 'stateful_shell_route.g.dart';

// <<skills/flutter-go-router/references/shell-route.md > StatefulShellRoute (Preserve Tab State) #1>>

// <<skills/flutter-go-router/references/shell-route.md > Using StatefulNavigationShell #1 | const [...] -> tabs>>

class HomeRoute extends GoRouteData with $HomeRoute {
  const HomeRoute();

  @override
  Widget build(BuildContext context, GoRouterState state) => const HomeScreen();
}

class HomeDetailRoute extends GoRouteData with $HomeDetailRoute {
  const HomeDetailRoute();

  @override
  Widget build(BuildContext context, GoRouterState state) => const HomeScreen();
}

class SearchRoute extends GoRouteData with $SearchRoute {
  const SearchRoute();

  @override
  Widget build(BuildContext context, GoRouterState state) => const SearchScreen();
}
