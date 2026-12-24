import 'package:firebase_analytics/firebase_analytics.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_core_platform_interface/test.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:my_app/firebase/analytics.dart';
import 'package:my_app/firebase/performance.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  test('Firebase must be initialized first', () {
    expect(() => FirebaseAnalytics.instance, throwsA(isA<FirebaseException>()));
  });

  test('after that, the samples can be created', () async {
    setupFirebaseCoreMocks();
    await Firebase.initializeApp();
    expect(observedRouters(), hasLength(1));
    AnalyticsService();
    PerformanceInterceptor();
    const ScreenTraceWidget(screenName: 'home', child: SizedBox());
  });
}
