import 'dart:io';
import 'package:image_picker/image_picker.dart';
import 'package:material_ui/material_ui.dart';
import 'package:supabase_flutter/supabase_flutter.dart' show Supabase;
import 'image_picker_single.dart';

// <<skills/flutter-image-picker/SKILL.md > Multiple Image Selection #1>>

// <<skills/flutter-image-picker/SKILL.md > Video Selection #1>>

class SelectedImage extends StatefulWidget {
  const SelectedImage({super.key});

  @override
  State<SelectedImage> createState() => SelectedImageState();
}

class SelectedImageState extends State<SelectedImage> {
  // <<skills/flutter-image-picker/SKILL.md > Display Selected Image #1 | until // after>>

  void select(XFile image) {
    // <<skills/flutter-image-picker/SKILL.md > Display Selected Image #1 | from // after | until // display>>
  }

  @override
  Widget build(BuildContext context) => Column(
    children: [
      // <<skills/flutter-image-picker/SKILL.md > Display Selected Image #1 | from // display>>
    ],
  );
}

// <<skills/flutter-image-picker/SKILL.md > Upload to Supabase Storage #1>>

// <<skills/flutter-image-picker/SKILL.md > Source Selection Dialog #1>>
