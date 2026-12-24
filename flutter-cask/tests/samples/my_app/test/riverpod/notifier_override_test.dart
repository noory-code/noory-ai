import 'dart:async';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:my_app/riverpod/reader_code.dart';
import 'package:my_app/riverpod/todo_list.dart';
import 'package:my_app/riverpod/todo_list_page.dart';

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) => MaterialApp(home: Scaffold(body: TodoListPage()));
}

void main() {
  // <<skills/flutter-riverpod/references/testing.md > AsyncNotifier Override #1 | until // extend>>

  // <<skills/flutter-riverpod/references/testing.md > Testing Loading/Error States #1 | until class>>
}

// <<skills/flutter-riverpod/references/testing.md > AsyncNotifier Override #1 | from // extend>>

// <<skills/flutter-riverpod/references/testing.md > Testing Loading/Error States #1 | from class>>
