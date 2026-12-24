---
name: flutter-quick-actions
user-invocable: true
description: Home screen Quick Actions (3D Touch / Long Press)
metadata:
  version: "1.1.0"
  category: flutter-lib
  type: unit
  style: guide
  triggers: [quick_actions, home screen, 3D Touch, app icon, shortcut]
---

# Flutter Quick Actions

A shortcut menu that appears when the user long-presses the app icon on the home screen.

---

## Installation

```bash
flutter pub add quick_actions
```

---

## Quick Reference

### Basic Setup

```dart
import 'package:quick_actions/quick_actions.dart';

final quickActions = QuickActions();

// initialize at app startup
void initQuickActions() {
  quickActions.initialize((type) {
    // type is the value of the shortcutItem's type field
    switch (type) {
      case 'action_search':
        navigateToSearch();
        break;
      case 'action_new':
        navigateToNew();
        break;
    }
  });

  // set quick action items
  quickActions.setShortcutItems([
    ShortcutItem(
      type: 'action_search',
      localizedTitle: 'Search',
      icon: 'icon_search',  // iOS: asset name, Android: drawable name
    ),
    ShortcutItem(
      type: 'action_new',
      localizedTitle: 'Create New',
      icon: 'icon_add',
    ),
  ]);
}
```

### iOS Icon Setup

```
ios/Runner/Assets.xcassets/
└── icon_search.imageset/
    ├── Contents.json
    └── icon_search.png (25x25)
```

### Android Icon Setup

```
android/app/src/main/res/drawable/
└── icon_search.xml (Vector Drawable)
```

### Cold Start Handling

```dart
class MyApp extends StatefulWidget {
  @override
  State<MyApp> createState() => _MyAppState();
}

class _MyAppState extends State<MyApp> {
  final quickActions = QuickActions();
  String? _action;

  @override
  void initState() {
    super.initState();
    quickActions.initialize((type) {
      // also called with the action that started the app, before a Navigator may exist:
      // keep it in the state and let build choose the screen
      if (mounted) setState(() => _action = type);
    });
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      home: _action == 'action_search' ? SearchPage() : HomePage(),
    );
  }
}
```

### Dynamic Updates

```dart
// update quick actions after login
void updateQuickActionsForUser(User user) {
  quickActions.setShortcutItems([
    ShortcutItem(
      type: 'action_profile',
      localizedTitle: user.name,
      icon: 'icon_profile',
    ),
    ShortcutItem(
      type: 'action_favorites',
      localizedTitle: 'Favorites',
      icon: 'icon_star',
    ),
  ]);
}

// clear on logout
void clearQuickActions() {
  quickActions.clearShortcutItems();
}
```

---

## Common Issues

| Issue | Fix |
|------|------|
| Icon not showing | Check iOS Asset Catalog and Android drawable |
| Cold start action ignored | Call `initialize` early and keep the type until the first screen is built |
| Maximum 4 items | Both iOS and Android display up to 4 shortcuts |
| Not working on simulator | Test on a real device |

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
