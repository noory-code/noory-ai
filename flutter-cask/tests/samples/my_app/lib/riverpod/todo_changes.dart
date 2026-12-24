import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'reader_code.dart';

part 'todo_changes.g.dart';

// <<skills/flutter-riverpod/references/async-notifier.md > State Changes #1>>

// What the sample calls and leaves to the reader.
extension on TodoList {
  Future<List<Todo>> _fetchTodos() => fetchTodos();
  Future<Todo> _createTodo(String title) async => Todo(id: title, title: title);
  Future<void> _deleteTodo(String id) async {}
}

class RefreshableTodoList extends TodoList {
  // <<skills/flutter-riverpod/references/async-notifier.md > Refresh #1 | from // from inside>>
}
