---
name: flutter-firebase-analytics
user-invocable: true
description: Firebase Analytics event tracking and user analysis
metadata:
  version: "1.1.0"
  category: flutter-firebase
  type: unit
  style: guide
  triggers: [firebase_analytics, analytics, event tracking, user analysis, GA]
---

# Flutter Firebase Analytics

Track user behavior with Firebase Analytics. Log events, screen views, and user properties.

---

## Installation

```bash
flutter pub add firebase_core
flutter pub add firebase_analytics
```

## Prerequisites

- Firebase project configured
- `flutterfire configure` has been run

---

## Quick Reference

### Initialization

```dart
import 'package:firebase_analytics/firebase_analytics.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:flutter/widgets.dart';
import 'firebase_options.dart';  // made by `flutterfire configure`

final analytics = FirebaseAnalytics.instance;

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await Firebase.initializeApp(options: DefaultFirebaseOptions.currentPlatform);
  runApp(MyApp());
}
```

### Screen View Tracking

```dart
// log on each screen transition
await analytics.logScreenView(
  screenName: 'home_screen',
  screenClass: 'HomeScreen',
);

// integrate with GoRouter
GoRouter(
  observers: [FirebaseAnalyticsObserver(analytics: analytics)],
  routes: [/* your routes */],
)
```

### Custom Events

```dart
// basic event
await analytics.logEvent(
  name: 'button_click',
  parameters: {
    'button_name': 'submit',
    'screen': 'login',
  },
);

// search event
await analytics.logSearch(searchTerm: 'whiskey');

// share event
await analytics.logShare(
  contentType: 'product',
  itemId: 'product_123',
  method: 'email',
);
```

### E-commerce Events

```dart
// view item
await analytics.logViewItem(
  currency: 'USD',
  value: 49.99,
  items: [
    AnalyticsEventItem(
      itemId: 'SKU_123',
      itemName: 'Whiskey',
      itemCategory: 'Liquor',
      price: 49.99,
    ),
  ],
);

// add to cart
await analytics.logAddToCart(
  currency: 'USD',
  value: 49.99,
  items: [AnalyticsEventItem(itemId: 'SKU_123', itemName: 'Whiskey')],
);

// purchase complete
await analytics.logPurchase(
  currency: 'USD',
  value: 49.99,
  transactionId: 'TXN_123',
  items: [AnalyticsEventItem(itemId: 'SKU_123', itemName: 'Whiskey')],
);
```

### User Properties

```dart
// set user ID
await analytics.setUserId(id: 'user_123');

// custom property
await analytics.setUserProperty(
  name: 'membership_level',
  value: 'gold',
);

// reset on logout
await analytics.setUserId(id: null);
```

### Analytics Service Class

```dart
class AnalyticsService {
  final _analytics = FirebaseAnalytics.instance;

  Future<void> logLogin(String method) async {
    await _analytics.logLogin(loginMethod: method);
  }

  Future<void> logSignUp(String method) async {
    await _analytics.logSignUp(signUpMethod: method);
  }

  Future<void> setUser(String userId, {String? level}) async {
    await _analytics.setUserId(id: userId);
    if (level != null) {
      await _analytics.setUserProperty(name: 'level', value: level);
    }
  }
}
```

---

## Common Issues

| Issue | Fix |
|------|------|
| Event not visible | Use DebugView (-FIRDebugEnabled); the dashboard has a 24-hour delay |
| Missing parameters | An event takes up to 25 parameters; a name can have 40 characters, a text value 100 |
| Event name error | Use lowercase with underscores; cannot start with a number |
| Data not real-time | Only DebugView is real-time; the main dashboard has a delay |

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
