import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:my_app/my_widget.dart';

final page = MaterialApp(
  home: Scaffold(
    body: Column(
      children: [
        const TextField(),
        ElevatedButton(key: const Key('submit_button'), onPressed: () {}, child: const Text('Hello')),
        const Icon(Icons.add),
        Expanded(
          child: ListView(
            children: [
              const ListTile(title: Text('Item')),
              for (var i = 0; i < 60; i++) ListTile(title: Text('Item $i')),
            ],
          ),
        ),
      ],
    ),
  ),
);

void matchers(Finder finder) {
  // <<skills/flutter-test-widget/SKILL.md > Matchers #1>>
}

void main() {
  testWidgets('finders', (tester) async {
    await tester.pumpWidget(page);
    for (final finder in [
      // <<skills/flutter-test-widget/SKILL.md > Finders #1 | list>>
    ]) {
      expect(finder, findsOneWidget);
    }
  });

  testWidgets('interactions', (tester) async {
    await tester.pumpWidget(page);
    // <<skills/flutter-test-widget/SKILL.md > Interactions #1>>
    expect(find.text('Item 50'), findsOneWidget);
  });

  // <<skills/flutter-test-widget/SKILL.md > Example: Counter Test #1>>
}
