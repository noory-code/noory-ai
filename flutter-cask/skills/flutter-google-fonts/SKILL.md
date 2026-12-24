---
name: flutter-google-fonts
user-invocable: true
description: Applying fonts using google_fonts
metadata:
  version: "1.1.0"
  category: flutter-lib
  type: unit
  style: guide
  triggers: [google_fonts, font, google fonts, typography]
---

# Flutter Google Fonts

Download and apply Google Fonts at runtime.

---

## Installation

```bash
flutter pub add google_fonts
```

> google_fonts 9 works with the `material_ui` package: its text themes do not fit a `ThemeData` from
> `package:flutter/material.dart`. If your app imports that library, install `google_fonts:^8.2.1`.

---

## Quick Reference

```dart
import 'package:google_fonts/google_fonts.dart';

// basic usage (static method)
Text(
  'Hello World',
  style: GoogleFonts.lato(),
)

// customize style
Text(
  'Hello World',
  style: GoogleFonts.lato(
    fontSize: 24,
    fontWeight: FontWeight.bold,
    color: Colors.black,
  ),
)

// dynamic font name
Text(
  'Hello World',
  style: GoogleFonts.getFont('Noto Sans KR'),
)

// apply font on top of an existing TextStyle
Text(
  'Hello World',
  style: GoogleFonts.lato(textStyle: existingStyle),
)
```

### App-wide Application

```dart
MaterialApp(
  theme: ThemeData(
    textTheme: GoogleFonts.latoTextTheme(),
  ),
)

// apply font while preserving the existing theme's styles
MaterialApp(
  theme: ThemeData(
    textTheme: GoogleFonts.latoTextTheme(
      Theme.of(context).textTheme,
    ),
  ),
)
```

### Font Preloading

```dart
// main.dart
import 'package:google_fonts/google_fonts.dart';
import 'package:material_ui/material_ui.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();

  // preload fonts before the app starts
  await GoogleFonts.pendingFonts([
    GoogleFonts.lato(),
    GoogleFonts.notoSansKr(),  // one for each script your app shows; this one is for Korean
  ]);

  runApp(MyApp());
}
```

### Offline Usage (Asset Bundling)

```yaml
# pubspec.yaml
flutter:
  assets:
    - assets/google_fonts/
```

```
# folder structure
assets/
└── google_fonts/
    ├── Lato-Regular.ttf
    ├── Lato-Bold.ttf
    └── NotoSansKR-Regular.ttf
```

> When included in the app bundle, fonts are available immediately without a runtime download.

---

## Common Issues

| Issue | Fix |
|------|------|
| Font not visible | Check internet connection or use asset bundling |
| Boxes in place of letters | Use a font that covers the script, such as `Noto Sans KR` for Korean or `Noto Sans Arabic` for Arabic |
| Slow first load | Preload with `pendingFonts()` |
| App size increase | Include only the needed weights in assets |

---

## Commonly Used Fonts

| Use Case | Font |
|------|------|
| English body | Lato, Roboto, Open Sans |
| English heading | Montserrat, Poppins |
| Korean | Noto Sans KR, Nanum Gothic |
| Code | Fira Code, JetBrains Mono |

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
