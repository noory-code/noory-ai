---
name: flutter-go-router
user-invocable: true
description: Type-safe routing using go_router + go_router_builder
metadata:
  version: "1.1.0"
  category: flutter-lib
  type: unit
  style: guide
  triggers: [go_router, routing, navigation, deep link]
---

# Flutter Go Router

Code-generation-based type-safe routing using go_router_builder.

---

## Installation

```bash
# required
flutter pub add go_router
flutter pub add dev:go_router_builder
flutter pub add dev:build_runner
```

> go_router 18 works with the `material_ui` package. If your app imports `package:flutter/material.dart`,
> either move it to `material_ui` first (`flutter pub add material_ui`, then
> `dart fix --apply --code=migrate_design_widgets`), or install `go_router:^17.5.0`.

## Code Generation

```bash
# one-time build
dart run build_runner build

# watch mode
dart run build_runner watch
```

---

## Quick Reference

```dart
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

part 'router.g.dart';

// route definition
// `with $HomeRoute` is required: the generated mixin holds go(), push() and location
@TypedGoRoute<HomeRoute>(
  path: '/',
  routes: [
    TypedGoRoute<ProfileRoute>(path: 'profile/:userId'),
    TypedGoRoute<SettingsRoute>(path: 'settings'),
  ],
)
class HomeRoute extends GoRouteData with $HomeRoute {
  const HomeRoute();

  @override
  Widget build(BuildContext context, GoRouterState state) {
    return const HomeScreen();
  }
}

class ProfileRoute extends GoRouteData with $ProfileRoute {
  const ProfileRoute({required this.userId});

  final String userId;

  @override
  Widget build(BuildContext context, GoRouterState state) {
    return ProfileScreen(userId: userId);
  }
}

class SettingsRoute extends GoRouteData with $SettingsRoute {
  const SettingsRoute();

  @override
  Widget build(BuildContext context, GoRouterState state) {
    return const SettingsScreen();
  }
}

// GoRouter setup
final router = GoRouter(routes: $appRoutes);

// App setup
class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MaterialApp.router(routerConfig: router);
  }
}
```

### Navigation

```dart
// type-safe navigation
const HomeRoute().go(context);
ProfileRoute(userId: 'user-123').go(context);

// push (add to stack)
ProfileRoute(userId: 'user-123').push(context);

// replace (replace current screen)
const SettingsRoute().replace(context);
```

### ShellRoute (BottomNav)

When no route has the path `/`, as here, tell the router where to start:
`GoRouter(routes: $appRoutes, initialLocation: '/home')`.

```dart
@TypedStatefulShellRoute<MainShellRoute>(
  branches: [
    TypedStatefulShellBranch<HomeBranch>(
      routes: [TypedGoRoute<HomeRoute>(path: '/home')],
    ),
    TypedStatefulShellBranch<SearchBranch>(
      routes: [TypedGoRoute<SearchRoute>(path: '/search')],
    ),
  ],
)
class MainShellRoute extends StatefulShellRouteData {
  const MainShellRoute();

  @override
  Widget builder(context, state, StatefulNavigationShell shell) {
    return Scaffold(
      body: shell,
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: shell.currentIndex,
        onTap: shell.goBranch,
        items: [...],
      ),
    );
  }
}

class HomeBranch extends StatefulShellBranchData {
  const HomeBranch();
}

class SearchBranch extends StatefulShellBranchData {
  const SearchBranch();
}
```

---

## Common Issues

| Issue | Fix |
|------|------|
| `Should be generated` error, or no `go()` | Add the generated mixin: `extends GoRouteData with $HomeRoute` |
| Route not found | Verify that `$appRoutes` is used in the GoRouter |
| Parameter type error | Check the `:param` format in the path |
| Build error | Run `dart run build_runner build` |
| Deep link not working | Configure AndroidManifest.xml and Info.plist |

---

## References

| File | Description |
|------|------|
| [routes.md](references/routes.md) | GoRouteData, parameters, query strings |
| [navigation.md](references/navigation.md) | go vs push, redirect, guard |
| [shell-route.md](references/shell-route.md) | ShellRoute, nested navigation |

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
