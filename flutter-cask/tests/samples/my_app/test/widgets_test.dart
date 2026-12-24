import 'package:flutter/services.dart';
import 'package:flutter_screenutil/flutter_screenutil.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:my_app/widgets/mfa_page.dart';
import 'package:my_app/widgets/pinput.dart';
import 'package:my_app/widgets/screenutil.dart';
import 'package:my_app/widgets/screenutil_main.dart' as screenutil;
import 'package:my_app/widgets/shimmer.dart';
import 'package:my_app/widgets/svg.dart';

void main() {
  testWidgets('screenutil scales a 375 x 812 design', (tester) async {
    tester.view.physicalSize = const Size(750, 1624);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(screenutil.MyApp());
    expect(tester.getSize(find.byType(Container)), const Size(200, 100));
    expect(100.w, 200);
    sizes();
    screenInfo();
  });

  testWidgets('shimmers', (tester) async {
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: Builder(
            builder: (context) => ListView(
              children: [
                ...shimmers(context),
                buildShimmerCard(),
                SizedBox(height: 200, child: buildShimmerList()),
              ],
            ),
          ),
        ),
      ),
    );
    expect(tester.takeException(), isNull);
  });

  testWidgets('pinput clears a wrong code and drops the error after a right one', (tester) async {
    await tester.pumpWidget(const MaterialApp(home: Scaffold(body: PinWithError())));
    final state = tester.state<PinWithErrorState>(find.byType(PinWithError));
    await tester.enterText(find.byType(EditableText), '000000');
    await tester.pumpAndSettle();
    expect(state.hasError, isTrue);
    expect(pinController.text, isEmpty);
    await tester.enterText(find.byType(EditableText), '123456');
    await tester.pumpAndSettle();
    expect(state.hasError, isFalse);
  });

  testWidgets('other pin fields', (tester) async {
    for (final field in [...basicUsage(), ...customStyle(), ...restrictedAndAutoFilled(), MfaVerifyPage()]) {
      await tester.pumpWidget(
        MaterialApp(home: Scaffold(body: KeyedSubtree(key: UniqueKey(), child: field))),
      );
      await tester.enterText(find.byType(EditableText), '12');
      await tester.pump(const Duration(seconds: 1)); // the cursor blinks, so it never settles
    }
  });

  testWidgets('svg assets', (tester) async {
    const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"><path d="M0 0h1v1H0z"/></svg>';
    tester.binding.defaultBinaryMessenger.setMockMessageHandler(
      'flutter/assets',
      (_) async => ByteData.sublistView(Uint8List.fromList(svg.codeUnits)),
    );
    late BuildContext context;
    await tester.pumpWidget(MaterialApp(home: Builder(builder: (c) => Text('${context = c}'))));
    await tester.runAsync(() => precacheSvgs(context));
    expect(tester.takeException(), isNull);
  });
}
