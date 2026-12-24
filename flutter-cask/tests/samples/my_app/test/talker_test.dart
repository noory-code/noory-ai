import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:my_app/talker/talker_samples.dart';

void main() {
  testWidgets('a custom log shows in the viewer', (tester) async {
    customLog();
    await tester.pumpWidget(
      MaterialApp(home: Scaffold(body: Builder(builder: (context) => developerMenu(context).single))),
    );
    await tester.tap(find.text('View Logs'));
    await tester.pumpAndSettle();
    expect(find.textContaining('GET /users'), findsWidgets);
  });
}
