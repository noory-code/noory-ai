# Radio Button

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/radio-button/overview |
| Guidelines | https://m3.material.io/components/radio-button/guidelines |
| Specs | https://m3.material.io/components/radio-button/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Radio | `Radio<T>` |
| With label | `RadioListTile<T>` |

## When to use it

- For exclusive choices, where exactly one option must be selected
- When there are only 2–5 options and all should be visible at once
- For settings with one clear choice, such as payment or shipping method
- With 6 or more options, use a DropdownMenu instead

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Vertical list, full-width RadioListTile |
| Tablet (medium) | 2 columns possible |
| Desktop/Web (expanded) | Inline in a row, or a 2–3 column form layout, with hover |

## Variants

- **Standard** — Radio on its own
- **With label** — RadioListTile (includes the label)

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Radio Button Guide" frame in Pencil.
Draw everything inside this single "Radio Button Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/radio-button/overview

---

## Frame settings
- Name: "Radio Button Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Radio Button"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · radio-button"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/radio-button/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · For exclusive choices, where exactly one option must be selected
  · When there are only 2–5 options and all should be visible at once
  · With 6 or more options, use a DropdownMenu instead

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Stack the 2 states vertically, gap 16px

  ┌─ Unselected ──────────────────────┐
  │  20×20dp circle                   │
  │  border: 2dp, Outline (Outline)   │
  │  Inside: empty                    │
  │  touch target: 48×48dp            │
  └───────────────────────────────────┘

  ┌─ Selected ────────────────────────┐
  │  20×20dp circle                   │
  │  border: 2dp, Primary (Primary)   │
  │  Inside: 10dp filled circle       │
  │  Inner color: Primary (Primary)   │
  └───────────────────────────────────┘

  RadioListTile example (width 320dp):
  ┌─────────────────────────────────────┐
  │  ○  Option 1  (16sp, On-Surface)      │
  │  ●  Option 2  (16sp, On-Surface)      │
  │  ○  Option 3  (16sp, On-Surface)      │
  └─────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Selected Radio large and connect numbered labels:
  1. Outer ring — 20dp circle, 2dp border (selected: primary / unselected: onSurfaceVariant)
  2. Inner fill — 10dp circle, primary
  3. Touch target — 48×48dp (accessibility minimum)
  4. State layer — hover/focus ripple (based on primary)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property         | Value            | Token                        |
  |------------------|------------------|------------------------------|
  | Outer circle     | 20 dp            | —                            |
  | Inner circle     | 10 dp            | —                            |
  | Border width     | 2 dp             | —                            |
  | Touch target     | 48 × 48 dp       | —                            |
  | Selected color   | primary          | colorScheme.primary          |
  | Unselected color | onSurfaceVariant | colorScheme.onSurfaceVariant |
  | Label TextStyle  | bodyLarge        | textTheme.bodyLarge          |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Vertical list, full width  │
  │  → RadioListTile            │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  2 columns possible         │
  │  → RadioListTile            │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ─────────┐
  │  Inline in a row, with hover │
  │  → Radio + label             │
  └──────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Radio Button Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  RadioButton/Unselected — not selected:
  · Component name: "RadioButton/Unselected"
  · Outer circle: 20dp, border 2dp, On-Surface-Variant
  · Inside: empty
  · Touch target: 48×48dp

  RadioButton/Selected — selected:
  · Component name: "RadioButton/Selected"
  · Outer circle: 20dp, border 2dp, Primary
  · Inner circle: 10dp, filled with Primary
  · Touch target: 48×48dp


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // RadioGroup holds the choice for every radio inside it
  RadioGroup<String>(
    groupValue: _selected,
    onChanged: (v) => setState(() => _selected = v),
    child: Column(children: [
      Radio<String>(value: 'option1'),          // standard
      RadioListTile<String>(                    // with label
        title: Text('Option 2'),
        value: 'option2',
      ),
    ]),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// RadioGroup holds the choice for every radio inside it (Flutter 3.35+).
// Before that, each radio took groupValue and onChanged itself.
String? _selected = 'option1'; // a field of your State

// RadioListTile group — basic (colors come from the theme)
RadioGroup<String>(
  groupValue: _selected,
  onChanged: (v) => setState(() => _selected = v),
  child: Column(
    children: [
      RadioListTile<String>(
        title: const Text('Option 1'),
        value: 'option1',
      ),
      RadioListTile<String>(
        title: const Text('Option 2'),
        subtitle: const Text('Supporting text'), // supporting text
        value: 'option2',
      ),
      // Disabled
      RadioListTile<String>(
        title: const Text('Disabled Option'),
        value: 'disabled',
        enabled: false,
      ),
    ],
  ),
)

// Radio on its own (place the label yourself), also inside a RadioGroup
Row(
  children: [
    Radio<String>(value: 'option1'),
    const Text('Option 1'),
  ],
)
```
