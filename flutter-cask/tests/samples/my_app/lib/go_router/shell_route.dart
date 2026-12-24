import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'screens.dart';

part 'shell_route.g.dart';

// <<skills/flutter-go-router/references/shell-route.md > Basic Structure #1>>

// <<skills/flutter-go-router/references/shell-route.md > BottomNavigationBar Integration #1>>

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

class ProfileRoute extends GoRouteData with $ProfileRoute {
  const ProfileRoute();

  @override
  Widget build(BuildContext context, GoRouterState state) => const HomeScreen();
}
