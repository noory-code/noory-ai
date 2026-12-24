import 'package:material_ui/material_ui.dart';

Future<bool> verifyOtp(String pin) async => pin == '123456';

// <<skills/flutter-pinput/SKILL.md > Basic Usage #1 | until Pinput(>>

List<Widget> basicUsage() => [
  // <<skills/flutter-pinput/SKILL.md > Basic Usage #1 | from Pinput( | list>>
];

List<Widget> customStyle() {
  // <<skills/flutter-pinput/SKILL.md > Custom Style #1 | until Pinput(>>
  return [
    // <<skills/flutter-pinput/SKILL.md > Custom Style #1 | from Pinput( | list>>
  ];
}

PinTheme underlineStyle() {
  // <<skills/flutter-pinput/SKILL.md > Underline Style #1>>
  return defaultPinTheme;
}

PinTheme circleStyle() {
  // <<skills/flutter-pinput/SKILL.md > Circle Style #1>>
  return defaultPinTheme;
}

class PinWithError extends StatefulWidget {
  const PinWithError({super.key});

  @override
  State<PinWithError> createState() => PinWithErrorState();
}

class PinWithErrorState extends State<PinWithError> {
  final errorPinTheme = const PinTheme();

  // <<skills/flutter-pinput/SKILL.md > Error State Handling #1 | until Pinput(>>

  @override
  Widget build(BuildContext context) => Column(
    children: [
      // <<skills/flutter-pinput/SKILL.md > Error State Handling #1 | from Pinput( | list>>
    ],
  );
}

// <<skills/flutter-pinput/SKILL.md > SMS Auto-fill #1 | until Pinput(>>

List<Widget> restrictedAndAutoFilled() => [
  // <<skills/flutter-pinput/SKILL.md > SMS Auto-fill #1 | from Pinput( | list>>
  // <<skills/flutter-pinput/SKILL.md > Input Restrictions #1 | list>>
];
