import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:material_ui/material_ui.dart';
import 'package:my_app/riverpod/reader_code.dart';

class MyApp extends ConsumerWidget {
  @override
  Widget build(BuildContext context, WidgetRef ref) => MaterialApp(home: Text(ref.watch(userProvider).name));
}

void main() {
  // <<skills/flutter-riverpod/references/testing.md > Provider Override #1>>
}
