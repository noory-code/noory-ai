import 'dart:async';
import 'package:material_ui/material_ui.dart';

// <<skills/flutter-in-app-purchase/SKILL.md > Initialization #1 | until void dispose>>

  // <<skills/flutter-in-app-purchase/SKILL.md > Load Products #1>>

  // <<skills/flutter-in-app-purchase/SKILL.md > Initiate a Purchase #1>>

  // <<skills/flutter-in-app-purchase/SKILL.md > Handle Purchase Updates #1>>

  // <<skills/flutter-in-app-purchase/SKILL.md > Server Verification #1>>

  // <<skills/flutter-in-app-purchase/SKILL.md > Restore Purchases #1>>

  // <<skills/flutter-in-app-purchase/SKILL.md > Initialization #1 | from void dispose>>

final iapService = IAPService();

void _handleError(IAPError error) {}

Future<bool> verifyOnServer({
  required String productId,
  required String receipt,
  required String source,
}) async => true;

Future<void> enablePremium(String productId) async {}

// <<skills/flutter-in-app-purchase/SKILL.md > UI Example #1>>
