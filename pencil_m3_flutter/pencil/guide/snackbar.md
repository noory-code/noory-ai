# Snackbar

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/snackbar/overview |
| Guidelines | https://m3.material.io/components/snackbar/guidelines |
| Specs | https://m3.material.io/components/snackbar/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Snackbar | `SnackBar` |
| How to show it | `ScaffoldMessenger.of(context).showSnackBar()` |

## When to use it

- For brief feedback on a user action (saved, deleted, etc.)
- To offer a single action button with it, such as Undo
- For temporary notices not important enough for a dialog
- For non-blocking messages that disappear after 4 seconds

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full-width Snackbar at the bottom of the screen |
| Tablet (medium) | Bottom center, fixed width (max 640dp) |
| Desktop/Web (expanded) | Bottom left or bottom center, fixed width; several can stack |

## Variants

- **Text only** — message only
- **With action** — message + a single action button (e.g. Undo)

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Snackbar Guide" frame in Pencil.

Draw everything inside this single "Snackbar Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)
Reference: https://m3.material.io/components/snackbar/overview

---

## Frame settings
- Name: "Snackbar Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Snackbar"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · snackbar"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/snackbar/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · For brief feedback on a user action (saved, deleted)
  · To offer a single action button with it, such as Undo
  · For non-blocking messages that disappear after 4 seconds

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Stack 2 variants vertically (width 320dp), gap 16px

  ┌─ Text only (width 320dp) ─────────────────────────┐
  │  height: 48dp                                     │
  │  Background: Inverse Surface (dark background)    │
  │  corner: 4dp                                      │
  │  Text: "Message sent"  (14sp, Inverse On-Surface) │
  │  Horizontal padding: 16dp                         │
  └───────────────────────────────────────────────────┘

  ┌─ With action (width 320dp) ────────────────────────┐
  │  height: 48dp                                      │
  │  Background: Inverse Surface                       │
  │  corner: 4dp                                       │
  │  Text: "Email deleted"  (14sp, Inverse On-Surface) │
  │  Right: "UNDO" button  (14sp, Inverse Primary)     │
  └────────────────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the With action Snackbar large and connect numbered labels:
  1. Container — inverseSurface, corner 4dp, elevation 3
  2. Supporting text — bodyMedium (onInverseSurface)
  3. Action button — labelLarge (inversePrimary), TextButton
  4. Icon button (optional) — close X icon (onInverseSurface)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property         | Value            | Token                        |
  |------------------|------------------|------------------------------|
  | Min height       | 48 dp            | —                            |
  | Corner radius    | 4 dp             | —                            |
  | Horizontal pad   | 16 dp            | —                            |
  | Text TextStyle   | bodyMedium       | textTheme.bodyMedium         |
  | Action TextStyle | labelLarge       | textTheme.labelLarge         |
  | Elevation        | Level 3          | AppElevation.level3          |
  | Container bg     | inverseSurface   | colorScheme.inverseSurface   |
  | Text color       | onInverseSurface | colorScheme.onInverseSurface |
  | Action color     | inversePrimary   | colorScheme.inversePrimary   |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Bottom full width          │
  │  → ScaffoldMessenger        │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Bottom center, max 640dp   │
  │  → ScaffoldMessenger        │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ──────────┐
  │  Bottom left or bottom center │
  │  → ScaffoldMessenger          │
  └───────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Snackbar Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  Snackbar/TextOnly — message only:
  · Component name: "Snackbar/TextOnly"
  · Height: 48dp, width: 320dp, corner: 4dp
  · Background: Inverse Surface, Elevation Level 3
  · Text: 14sp, Inverse On-Surface
  · Horizontal padding: 16dp

  Snackbar/WithAction — message + action button:
  · Component name: "Snackbar/WithAction"
  · Same structure
  · Action button: 14sp medium, Inverse Primary (right-aligned)


  No states — shown in a single state only

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  ScaffoldMessenger.of(context).showSnackBar(
    SnackBar(
      content: Text('Email deleted'),
      action: SnackBarAction(
        label: 'UNDO',
        onPressed: () {},
      ),
    ),
  );

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// Text only — basic (colors come from the theme)
ScaffoldMessenger.of(context).showSnackBar(
  const SnackBar(
    content: Text('Message sent.'),
  ),
);

// With action (Undo) — undo button
ScaffoldMessenger.of(context).showSnackBar(
  SnackBar(
    content: const Text('Email deleted.'),
    action: SnackBarAction(
      label: 'Undo',
      onPressed: () {},
    ),
  ),
);

// behavior: floating — floats above the screen (M3 default)
ScaffoldMessenger.of(context).showSnackBar(
  SnackBar(
    content: const Text('Saved.'),
    behavior: SnackBarBehavior.floating,
    width: 320,  // fixed width (used when floating)
  ),
);

// duration — how long it shows (default 4 seconds)
ScaffoldMessenger.of(context).showSnackBar(
  SnackBar(
    content: const Text('Done'),
    duration: const Duration(seconds: 2),
  ),
);
```
