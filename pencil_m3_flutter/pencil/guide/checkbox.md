# Checkbox

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/checkbox/overview |
| Guidelines | https://m3.material.io/components/checkbox/guidelines |
| Specs | https://m3.material.io/components/checkbox/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Checkbox | `Checkbox` |
| With label | `CheckboxListTile` |

## When to use it

- For forms and settings lists where several items can be selected independently
- To show an on/off state (fits lists better than a Switch)
- When you need a tri-state (checked / unchecked / indeterminate)
- For checklists where one or more items are selected

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full-width CheckboxListTile, touch target of at least 48dp |
| Tablet (medium) | Same; a 2-column form layout is possible |
| Desktop/Web (expanded) | 2–3 column form layout, with hover states |

## Variants

- **Standard** — Checkbox on its own
- **With label** — CheckboxListTile (composite widget with a label)
- **Tri-state** — uses the tristate: true option

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Checkbox Guide" frame in Pencil.
Draw everything inside this single "Checkbox Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/checkbox/overview

---

## Frame settings
- Name: "Checkbox Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Checkbox"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · checkbox"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/checkbox/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · For forms and settings lists where several items can be selected
  · When you need a tri-state (checked / unchecked / indeterminate)
  · For checklists where one or more items are selected

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 3 variants side by side, gap 24px

  ┌─ Unchecked ────────────────────────┐
  │  18×18dp square                    │
  │  border: 2dp, Outline (Outline)    │
  │  Background: transparent           │
  │  corner: 2dp                       │
  └────────────────────────────────────┘

  ┌─ Checked ──────────────────────────┐
  │  18×18dp square                    │
  │  Background: Primary (Primary)     │
  │  Check icon: white, 12dp           │
  │  corner: 2dp                       │
  └────────────────────────────────────┘

  ┌─ Indeterminate ────────────────────┐
  │  18×18dp square                    │
  │  Background: Primary (Primary)     │
  │  Dash icon: white, 12dp            │
  │  corner: 2dp                       │
  └────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the CheckboxListTile large and connect numbered labels:
  1. Checkbox container — 18×18dp, corner 2dp
  2. State icon — check / dash / empty
  3. Touch target — 48×48dp (accessibility minimum)
  4. Label — 16sp, On-Surface (provided by ListTile)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property          | Value      |
  |-------------------|------------|
  | Size              | 18 × 18 dp |
  | Touch target      | 48 × 48 dp |
  | Corner radius     | 2 dp       |
  | Border width      | 2 dp       |
  | Color (checked)   | Primary    |
  | Color (unchecked) | Outline    |
  | Icon color        | On-Primary |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ───────────┐
  │  Full-width CheckboxListTile │
  │  → CheckboxListTile          │
  └──────────────────────────────┘

  ┌─ Tablet / medium ──────────────┐
  │  2-column form layout possible │
  │  → CheckboxListTile            │
  └────────────────────────────────┘

  ┌─ Desktop / expanded ───────────┐
  │  2–3 column form, hover states │
  │  → Checkbox + label            │
  └────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Checkbox Guide" frame and register each one as a reusable component
- Place 3 components side by side, gap 24px:

  Checkbox/Unchecked — not selected:
  · Component name: "Checkbox/Unchecked"
  · Box: 18×18dp, corner: 2dp
  · Background: transparent, border: On-Surface-Variant 2dp
  · Touch target: 48×48dp

  Checkbox/Checked — selected:
  · Component name: "Checkbox/Checked"
  · Box: 18×18dp, corner: 2dp
  · Background: Primary, check icon: On-Primary 12dp
  · Touch target: 48×48dp

  Checkbox/Indeterminate — in-between state:
  · Component name: "Checkbox/Indeterminate"
  · Box: 18×18dp, corner: 2dp
  · Background: Primary, dash icon: On-Primary 12dp
  · Touch target: 48×48dp


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Standard
  Checkbox(value: isChecked, onChanged: (v) => setState(() => isChecked = v!))

  // With label
  CheckboxListTile(
    title: Text('Option 1'),
    value: isChecked,
    onChanged: (v) => setState(() => isChecked = v!),
  )

  // Tri-state
  Checkbox(tristate: true, value: null, onChanged: (v) {})

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;
final tt = Theme.of(context).textTheme;

// Standard Checkbox
Checkbox(
  value: isChecked,
  activeColor: cs.primary,
  onChanged: (v) => setState(() => isChecked = v!),
)

// With label — CheckboxListTile (the full width is the touch target)
CheckboxListTile(
  title: Text('Receive notifications', style: tt.bodyMedium),
  subtitle: Text('Get marketing messages', style: tt.bodySmall?.copyWith(
    color: cs.onSurfaceVariant,
  )),
  value: isChecked,
  activeColor: cs.primary,
  contentPadding: EdgeInsets.symmetric(horizontal: AppSpacing.base), // 12dp
  onChanged: (v) => setState(() => isChecked = v!),
)

// Tri-state Checkbox
Checkbox(
  tristate: true,
  value: null, // null = indeterminate
  activeColor: cs.primary,
  onChanged: (v) {},
)
```
