// What the Riverpod samples expect from the reader's app.
import 'package:dio/dio.dart';
import 'package:flutter/widgets.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:supabase_flutter/supabase_flutter.dart' show Supabase, SupabaseClient;

part 'reader_code.g.dart';

class Todo {
  const Todo({required this.id, required this.title});

  factory Todo.fromJson(Map<String, dynamic> json) => Todo(id: json['id'], title: json['title']);

  final String id;
  final String title;
}

class User {
  const User({required this.id, required this.name});

  final String id;
  final String name;
}

class Post {}

class Message {
  const Message(this.text);

  factory Message.fromJson(Map<String, dynamic> json) => Message(json['text']);

  final String text;
}

class Notification {}

final dio = Dio();

Future<List<Todo>> fetchTodos() async => const [Todo(id: '1', title: 'Milk')];
Future<void> saveTodo(Todo todo) async {}
Future<Todo> fetchTodo(String id) async => Todo(id: id, title: 'Milk');
Future<Todo> updateTodo(String id, String title) async => Todo(id: id, title: title);
Future<List<Post>> fetchPosts(String userId, {required int page, required int limit}) async => [];
bool matchesFilter(Todo todo, String filter) => todo.title.contains(filter);

class TodoTile extends StatelessWidget {
  const TodoTile(this.todo, {super.key});

  final Todo todo;

  @override
  Widget build(BuildContext context) => Text(todo.title);
}

class MessageTile extends StatelessWidget {
  const MessageTile(this.message, {super.key});

  final Message message;

  @override
  Widget build(BuildContext context) => Text(message.text);
}

class Header extends StatelessWidget {
  const Header({super.key});

  @override
  Widget build(BuildContext context) => const Text('Header');
}

class Footer extends StatelessWidget {
  const Footer({super.key});

  @override
  Widget build(BuildContext context) => const Text('Footer');
}

class AuthRepository {}

class MockAuthRepository extends AuthRepository {}

class TodoRepository {
  Future<List<Todo>> fetchAll() async => [];
}

class PageViews {
  final pages = <String>[];

  void logPageView(String page) => pages.add(page);
}

@riverpod
SupabaseClient supabase(Ref ref) => Supabase.instance.client;

@riverpod
AuthRepository authRepository(Ref ref) => AuthRepository();

@riverpod
TodoRepository todoRepository(Ref ref) => TodoRepository();

@riverpod
User user(Ref ref) => const User(id: '1', name: 'Kim');

@riverpod
String filter(Ref ref) => '';

@riverpod
List<Todo> allTodos(Ref ref) => const [];

@Riverpod(keepAlive: true)
PageViews analytics(Ref ref) => PageViews();

@riverpod
class Error extends _$Error {
  @override
  String? build() => null;

  void show(String message) => state = message;
}
