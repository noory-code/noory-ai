import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';
import 'package:my_app/go_router/admin.dart' as admin;
import 'package:my_app/go_router/navigation.dart';
import 'package:my_app/go_router/nested_routes.dart' as nested;
import 'package:my_app/go_router/outside_shell.dart' as outside;
import 'package:my_app/go_router/route_values.dart';
import 'package:my_app/go_router/router.dart' as guide;
import 'package:my_app/go_router/shell_route.dart' as shell;
import 'package:my_app/go_router/stateful_shell_route.dart' as stateful;
import 'package:my_app/go_router/tab_bar.dart' as tab_bar;

void main() {
  Future<void> show(WidgetTester tester, GoRouter router) async {
    await tester.pumpWidget(MaterialApp.router(routerConfig: router));
    await tester.pumpAndSettle();
  }

  test('locations match the comments in the guide', () {
    expect(const UserRoute(userId: 'user-123').location, '/user/user-123');
    expect(const SearchRoute(query: 'flutter', page: 2).location, '/search?query=flutter&page=2');
    expect(const CategoryRoute(category: Category.popular).location, '/category/popular');
    expect(const nested.ProfileEditRoute(userId: 'user-123').location, '/profile/user-123/edit');
  });

  testWidgets('navigation', (tester) async {
    await tester.pumpWidget(guide.MyApp());
    await tester.pumpAndSettle();
    navigate(tester.element(find.text('HomeScreen')));
    await tester.pumpAndSettle();
    expect(find.text('SettingsScreen'), findsOneWidget);
  });

  for (final (name, routes) in [
    ('SKILL.md', tab_bar.$appRoutes),
    ('Basic Structure', shell.$appRoutes),
    ('StatefulShellRoute', stateful.$appRoutes),
  ]) {
    testWidgets('tabs of the shell: $name', (tester) async {
      final router = GoRouter(routes: routes, initialLocation: '/home');
      await show(tester, router);
      await tester.tap(find.byIcon(Icons.search));
      await tester.pumpAndSettle();
      expect(router.state.uri.path, '/search');
    });
  }

  test('routes outside the shell', () {
    expect(outside.$appRoutes.whereType<GoRoute>().map((route) => route.path), ['/login', '/onboarding']);
  });

  testWidgets('route-level redirect', (tester) async {
    await show(
      tester,
      GoRouter(routes: [...guide.$appRoutes, ...admin.$appRoutes], initialLocation: '/admin'),
    );
    expect(find.text('HomeScreen'), findsOneWidget);
  });

  testWidgets('error page', (tester) async {
    final router = routerWithErrorPage();
    await show(tester, router);
    router.go('/nowhere');
    await tester.pumpAndSettle();
    expect(find.text('ErrorScreen'), findsOneWidget);
  });
}
