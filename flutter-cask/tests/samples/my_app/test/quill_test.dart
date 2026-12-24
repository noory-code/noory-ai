import 'package:flutter_quill/flutter_quill.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:my_app/quill/app.dart';
import 'package:my_app/quill/basic_editor.dart';
import 'package:my_app/quill/editors.dart';

void main() {
  Future<void> show(WidgetTester tester, Widget editor) async {
    tester.view.physicalSize = const Size(2400, 2400);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(apps(Scaffold(body: editor)).single);
    await tester.pumpAndSettle();
  }

  testWidgets('basic editor', (tester) async {
    await show(tester, RichTextEditor());
    expect(find.byType(QuillSimpleToolbar), findsOneWidget);
  });

  testWidgets('options, change detection and saving', (tester) async {
    await show(tester, const Editors());
    final state = tester.state<EditorsState>(find.byType(Editors));
    state.controller.document.insert(0, 'text');
    state.controller.updateSelection(const TextSelection.collapsed(offset: 1), ChangeSource.local);
    await tester.pump();
    expect(state.hasChanges, isTrue);
    expect(await state.save(), contains('text'));
    expect(loadText().toPlainText(), 'Initial text\n');
  });

  testWidgets('post editor', (tester) async {
    String? saved;
    await show(tester, PostEditor(initialContent: r'[{"insert":"text\n"}]', onSave: (json) => saved = json));
    await tester.tap(find.text('Save'));
    expect(saved, contains('text'));
  });
}
