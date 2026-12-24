// The app that the samples of the test guides run.
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';
import 'riverpod/counter.dart';

void main() => runApp(const MyApp());

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) => const ProviderScope(child: MaterialApp(home: _HomePage()));
}

class _HomePage extends ConsumerWidget {
  const _HomePage();

  void _submit() {}

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Scaffold(
      body: Column(
        children: [
          const Text('Home'),
          Text('${ref.watch(counterProvider)}'),
          TextButton(
            key: const Key('login_button'),
            onPressed: () => Navigator.of(context).push(
              MaterialPageRoute<void>(builder: (_) => const Scaffold(body: Text('Welcome'))),
            ),
            child: const Text('Log in'),
          ),
          // <<skills/flutter-test-integration/SKILL.md > Using Keys (Required) #1 | list>>
        ],
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => ref.read(counterProvider.notifier).increment(),
        child: const Icon(Icons.add),
      ),
    );
  }
}
