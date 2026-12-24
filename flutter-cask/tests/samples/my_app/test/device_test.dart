// The native side of each plugin is replaced by a small fake.
import 'dart:async';
import 'package:connectivity_plus/connectivity_plus.dart';
import 'package:connectivity_plus_platform_interface/connectivity_plus_platform_interface.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:in_app_purchase/in_app_purchase.dart';
import 'package:in_app_purchase_platform_interface/in_app_purchase_platform_interface.dart';
import 'package:material_ui/material_ui.dart';
import 'package:my_app/device/connectivity.dart';
import 'package:my_app/device/image_picker.dart';
import 'package:my_app/device/in_app_purchase.dart';
import 'package:my_app/device/package_info.dart';
import 'package:my_app/device/quick_actions.dart' as quick_actions;
import 'package:my_app/device/secure_storage.dart';
import 'package:my_app/device/share.dart';
import 'package:package_info_plus/package_info_plus.dart';
import 'package:plugin_platform_interface/plugin_platform_interface.dart';
import 'package:quick_actions_platform_interface/quick_actions_platform_interface.dart';
import 'package:share_plus_platform_interface/share_plus_platform_interface.dart';

class FakeConnectivity extends Fake with MockPlatformInterfaceMixin implements ConnectivityPlatform {
  final changes = StreamController<List<ConnectivityResult>>.broadcast();

  @override
  Stream<List<ConnectivityResult>> get onConnectivityChanged => changes.stream;
}

class FakeQuickActions extends Fake with MockPlatformInterfaceMixin implements QuickActionsPlatform {
  @override
  Future<void> initialize(QuickActionHandler handler) async => handler('action_search');
}

class FakeStore extends Fake with MockPlatformInterfaceMixin implements InAppPurchasePlatform {
  final purchases = StreamController<List<PurchaseDetails>>.broadcast();
  final completed = <String>[];

  @override
  Stream<List<PurchaseDetails>> get purchaseStream => purchases.stream;

  @override
  Future<bool> isAvailable() async => true;

  @override
  Future<void> restorePurchases({String? applicationUserName}) async {}

  @override
  Future<void> completePurchase(PurchaseDetails purchase) async => completed.add(purchase.productID);
}

class FakeShare extends Fake with MockPlatformInterfaceMixin implements SharePlatform {
  ShareParams? shared;

  @override
  Future<ShareResult> share(ShareParams params) async {
    shared = params;
    return const ShareResult('', ShareResultStatus.success);
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('offline banner', (tester) async {
    final connectivity = ConnectivityPlatform.instance = FakeConnectivity();
    await tester.pumpWidget(ProviderScope(child: MaterialApp(home: OfflineBanner())));
    for (final (result, banner) in [
      (ConnectivityResult.none, findsOneWidget),
      (ConnectivityResult.wifi, findsNothing),
    ]) {
      connectivity.changes.add([result]);
      await tester.pumpAndSettle();
      expect(find.text('No internet connection'), banner);
    }
  });

  testWidgets('the quick action that starts the app opens its screen', (tester) async {
    QuickActionsPlatform.instance = FakeQuickActions();
    await tester.pumpWidget(quick_actions.MyApp());
    await tester.pump();
    expect(find.text('Search'), findsOneWidget);
  });

  test('a purchase that arrives during init is completed', () async {
    // The first use of InAppPurchase.instance connects to the real store, except on other platforms.
    debugDefaultTargetPlatformOverride = TargetPlatform.fuchsia;
    InAppPurchase.instance;
    debugDefaultTargetPlatformOverride = null;
    final store = InAppPurchasePlatform.instance = FakeStore();
    final service = IAPService();
    final initialized = service.init();
    store.purchases.add([
      PurchaseDetails(
        productID: 'coins_100',
        verificationData: PurchaseVerificationData(
          localVerificationData: '',
          serverVerificationData: '',
          source: 'app_store',
        ),
        transactionDate: null,
        status: PurchaseStatus.purchased,
      )..pendingCompletePurchase = true,
    ]);
    await initialized;
    await pumpEventQueue();
    expect(store.completed, ['coins_100']);
    service.dispose();
  });

  testWidgets('package info', (tester) async {
    PackageInfo.setMockInitialValues(
      appName: 'App',
      packageName: 'com.example.app',
      version: '1.2.3',
      buildNumber: '4',
      buildSignature: '',
    );
    await AppInfo.init();
    expect(AppInfo.fullVersion, '1.2.3+4');
    expect(await needsUpdate('1.2.4'), isTrue);
    expect(await needsUpdate('1.1.9'), isFalse);
    await tester.pumpWidget(
      MaterialApp(home: Scaffold(body: Builder(builder: (context) => Column(children: settings(context))))),
    );
    await tester.pumpAndSettle();
    expect(find.text('App v1.2.3'), findsOneWidget);
  });

  test('secure storage', () async {
    FlutterSecureStorage.setMockInitialValues({});
    expect(await basicUsageOfStorage(), 'abc123');
    await SecureTokenStorage.saveTokens(accessToken: 'a', refreshToken: 'r');
    expect(await SecureTokenStorage.getTokens(), (access: 'a', refresh: 'r'));
    await SecureTokenStorage.clearTokens();
    expect((await SecureTokenStorage.getTokens()).access, isNull);
  });

  testWidgets('the share button passes its own position', (tester) async {
    final platform = SharePlatform.instance = FakeShare();
    await tester.pumpWidget(MaterialApp(home: Scaffold(body: Center(child: shareButton().single))));
    await tester.tap(find.byIcon(Icons.share));
    expect(platform.shared!.sharePositionOrigin, tester.getRect(find.byType(IconButton)));
  });

  testWidgets('image source dialog', (tester) async {
    await tester.pumpWidget(MaterialApp(home: Scaffold(body: SizedBox())));
    showImageSourceDialog(tester.element(find.byType(SizedBox).last));
    await tester.pumpAndSettle();
    expect(find.text('Take Photo'), findsOneWidget);
  });
}
