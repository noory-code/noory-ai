import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:mockito/annotations.dart';
import 'package:mockito/mockito.dart';
import 'package:my_app/riverpod/reader_code.dart';
import 'package:my_app/riverpod/repository_todos.dart';
import 'mocking_test.mocks.dart';

class MyApp extends ConsumerWidget {
  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final todos = ref.watch(todoListProvider).value ?? [];
    return MaterialApp(home: Column(children: [for (final todo in todos) TodoTile(todo)]));
  }
}

@GenerateMocks([TodoRepository])
void main() {
  // <<skills/flutter-riverpod/references/testing.md > Mocking Dependencies #1 | from // test>>
}
