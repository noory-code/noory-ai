# Time Pickers

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/time-pickers/overview |
| Guidelines | https://m3.material.io/components/time-pickers/guidelines |
| Specs | https://m3.material.io/components/time-pickers/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Dial picker | `showTimePicker()` → `TimePickerDialog` |
| Input picker | `showTimePicker(initialEntryMode: TimePickerEntryMode.input)` |

## When to use it

- To pick a specific time, such as an alarm or a booking
- To pick hours and minutes on an intuitive dial
- To offer keyboard input as an accessible alternative
- When the format (12-hour or 24-hour) must follow the locale

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Dial time picker (Modal dialog) |
| Tablet (medium) | Dial or Input time picker |
| Desktop/Web (expanded) | Prefer the Input time picker (a dial is hard to use with a mouse) |

## Variants

- **Dial** — pick on a clock dial (default, best for touch)
- **Input** — type into text fields (best with a keyboard)

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Time Pickers Guide" frame in Pencil.

Draw everything inside this single "Time Pickers Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)
Reference: https://m3.material.io/components/time-pickers/overview

---

## Frame settings
- Name: "Time Pickers Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Time Pickers"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · time-pickers"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/time-pickers/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To pick a specific time, such as an alarm or a booking
  · To pick hours and minutes on an intuitive dial
  · To offer keyboard input as an accessible alternative

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 2 variants side by side, gap 24px

  ┌─ Dial Picker ───────────────────────┐
  │  Dialog (280×400dp)                 │
  │  Background: Surface Container High │
  │  corner: 28dp                       │
  │  Top: "Select time" (14sp)          │
  │  Hour:minute display (48sp bold):   │
  │    "09" (selected, Primary bg)      │
  │    " : "                            │
  │    "30" (Secondary Container bg)    │
  │  Clock dial: 200dp circle           │
  │    track: Surface Container         │
  │    Selection hand: Primary          │
  │    AM/PM toggle                     │
  │  Bottom: Cancel/OK buttons          │
  └─────────────────────────────────────┘

  ┌─ Input Picker ──────────────────────┐
  │  Dialog (280×220dp)                 │
  │  Background: Surface Container High │
  │  corner: 28dp                       │
  │  Top: "Enter time" (14sp)           │
  │  Hour:minute input fields:          │
  │    Outlined TextField × 2           │
  │    "09" "30"                        │
  │  AM/PM selector (SegmentedButton)   │
  │  Bottom: Cancel/OK buttons          │
  └─────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Dial Picker large and connect numbered labels:
  1. Dialog container — corner 28dp, Surface Container High
  2. Time display — Hour:Minute (48sp, Primary bg on the selected part)
  3. AM/PM selector
  4. Clock dial — circular dial with numbers
  5. Selection handle — Primary color hand
  6. Action buttons — Cancel/OK

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property          | Value                  |
  |-------------------|------------------------|
  | Dialog corner     | 28 dp                  |
  | Time display font | 48sp                   |
  | Dial diameter     | 200 dp                 |
  | Color (bg)        | Surface Container High |
  | Color (selected)  | Primary                |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Dial time picker (Modal)   │
  │  → showTimePicker()         │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Dial or Input              │
  │  → showTimePicker()         │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────────┐
  │  Prefer the Input time picker   │
  │  → showTimePicker(              │
  │      initialEntryMode:          │
  │      TimePickerEntryMode.input) │
  └─────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Time Pickers Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  TimePicker/Dial — clock dial:
  · Component name: "TimePicker/Dial"
  · Dialog: 280×400dp, corner 28dp
  · Background: Surface Container High
  · Hour:minute display: 48sp bold, selected background Primary Container
  · Dial: 256dp diameter, selection hand Primary
  · With AM/PM toggle

  TimePicker/Input — text input:
  · Component name: "TimePicker/Input"
  · Dialog: 280×220dp, corner 28dp
  · Background: Surface Container High
  · Hour:minute Outlined TextField × 2
  · With AM/PM SegmentedButton


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  // Dial (default)
  final time = await showTimePicker(
    context: context,
    initialTime: TimeOfDay.now(),
  );

  // Input mode
  final time = await showTimePicker(
    context: context,
    initialTime: TimeOfDay.now(),
    initialEntryMode: TimePickerEntryMode.input,
  );

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// Dial Time Picker (default)
Future<void> _pickTime(BuildContext context) async {
  final TimeOfDay? time = await showTimePicker(
    context: context,
    initialTime: TimeOfDay.now(),
    builder: (context, child) => Theme(
      data: Theme.of(context).copyWith(
        colorScheme: cs.copyWith(
          primary: cs.primary,
          onPrimary: cs.onPrimary,
          surface: cs.surfaceContainerHigh,
        ),
      ),
      child: child!,
    ),
  );
  if (time != null) {
    // Use time.hour and time.minute
  }
}

// Input Mode Time Picker
final TimeOfDay? time = await showTimePicker(
  context: context,
  initialTime: TimeOfDay.now(),
  initialEntryMode: TimePickerEntryMode.input,
);
```
