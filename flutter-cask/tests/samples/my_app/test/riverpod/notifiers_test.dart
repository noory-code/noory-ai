import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:my_app/riverpod/auth.dart';
import 'package:my_app/riverpod/example.dart' as guide;
import 'package:my_app/riverpod/family.dart';
import 'package:my_app/riverpod/reader_code.dart';
import 'package:my_app/riverpod/stream.dart';
import 'package:my_app/riverpod/todo_changes.dart';

void main() {
  late ProviderContainer container;
  setUp(() => container = ProviderContainer.test());

  test('adding keeps the todos that were there', () async {
    container.listen(guide.todoListProvider, (_, _) {});
    await container.read(guide.todoListProvider.future);
    await container.read(guide.todoListProvider.notifier).addTodo(const Todo(id: '2', title: 'Tea'));
    expect(container.read(guide.todoListProvider).requireValue.map((todo) => todo.id), ['1', '2']);
  });

  test('add and remove', () async {
    container.listen(todoListProvider, (_, _) {});
    await container.read(todoListProvider.future);
    await container.read(todoListProvider.notifier).addTodo('2');
    await container.read(todoListProvider.notifier).removeTodo('1');
    expect(container.read(todoListProvider).requireValue.map((todo) => todo.id), ['2']);
  });

  test('family', () async {
    expect(container.read(greetingProvider('Kim')), 'Hello, Kim');
    container.listen(todoDetailProvider('1'), (_, _) {});
    await container.read(todoDetailProvider('1').notifier).rename('Tea');
    expect(container.read(todoDetailProvider('1')).requireValue.title, 'Tea');
  });

  test('state with several fields', () {
    container.listen(authProvider, (_, _) {});
    container.read(authProvider.notifier).login(const User(id: '1', name: 'Kim'));
    expect(container.read(authProvider).isLoggedIn, isTrue);
  });

  test('stream controller', () async {
    container.listen(notificationStreamProvider, (_, _) {});
    container.read(notificationStreamProvider.notifier).push(Notification());
    await pumpEventQueue();
    expect(container.read(notificationStreamProvider).hasValue, isTrue);
  });
}
