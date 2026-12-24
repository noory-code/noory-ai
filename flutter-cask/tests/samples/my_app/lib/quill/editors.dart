import 'dart:convert';
import 'package:flutter_quill/flutter_quill.dart';
import 'package:material_ui/material_ui.dart';

Future<void> saveToDatabase(String json) async {}

QuillController loadJson(String savedContent) {
  // <<skills/flutter-quill/SKILL.md > Load Initial Content #1 | until // load from plain>>
  return controller;
}

Document loadText() {
  // <<skills/flutter-quill/SKILL.md > Load Initial Content #1 | from // load from plain>>
  return document;
}

class Editors extends StatefulWidget {
  const Editors({super.key});

  @override
  State<Editors> createState() => EditorsState();
}

class EditorsState extends State<Editors> {
  final _controller = QuillController.basic();
  bool _hasChanges = false;

  QuillController get controller => _controller;
  bool get hasChanges => _hasChanges;

  // <<skills/flutter-quill/SKILL.md > Change Detection #1>>

  Future<String> save() async {
    // <<skills/flutter-quill/SKILL.md > Save Content #1>>
    return json;
  }

  void makeReadOnly() {
    // <<skills/flutter-quill/SKILL.md > Read-only Mode #1 | until QuillEditor>>
  }

  @override
  Widget build(BuildContext context) => Column(
    children: [
      // <<skills/flutter-quill/SKILL.md > Custom Toolbar #1 | list>>
      for (final editor in [
        // <<skills/flutter-quill/SKILL.md > Read-only Mode #1 | from QuillEditor | list>>
        // <<skills/flutter-quill/SKILL.md > Placeholder #1 | list>>
        // <<skills/flutter-quill/SKILL.md > Editor Styling #1 | list>>
      ])
        Expanded(child: editor),
    ],
  );
}

// <<skills/flutter-quill/references/post-editor-example.md > PostEditor Full Example #1>>
