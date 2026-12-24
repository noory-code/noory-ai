import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'reader_code.dart';
import 'todo_list.dart';

// <<skills/flutter-riverpod/references/async-notifier.md > Usage in a Widget #1>>

void refresh(WidgetRef ref) {
  // <<skills/flutter-riverpod/references/async-notifier.md > Refresh #1 | until // from inside>>
}

void checkState(AsyncValue<int> state) {
  // <<skills/flutter-riverpod/references/async-notifier.md > AsyncValue Patterns #1 | until // access value | { ... } -> {}>>
}

List<Object?> readState(AsyncValue<int> state) => [
  // <<skills/flutter-riverpod/references/async-notifier.md > AsyncValue Patterns #1 | from // access value | until // transform | list>>
];

void transformState(AsyncValue<int> state) {
  // <<skills/flutter-riverpod/references/async-notifier.md > AsyncValue Patterns #1 | from // transform | => ... -> => 'text'>>
}
