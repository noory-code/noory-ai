# Chips

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/chips/overview |
| Guidelines | https://m3.material.io/components/chips/guidelines |
| Specs | https://m3.material.io/components/chips/specs |

## Flutter widget mapping

| M3 variant | Flutter widget | Elevated support |
|-----------|-------------|--------------|
| Assist | `ActionChip` | `ActionChip.elevated()` ✅ |
| Filter | `FilterChip` | `FilterChip.elevated()` ✅ |
| Input | `InputChip` | ❌ none |
| Suggestion | `ChoiceChip` | `ChoiceChip.elevated()` ✅ |

## When to use it

- **Filter** — to filter content by tag or category
- **Input** — to show user input such as email recipients and tags
- **Suggestion** — to suggest search completions or quick replies
- **Assist** — to offer a smart action in the current context

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Horizontally scrolling Chip row, or a Wrap layout |
| Tablet (medium) | Wrap layout, several rows allowed |
| Desktop/Web (expanded) | Wrap layout, hover states, consider a fixed filter panel |

## Variants

- Assist (ActionChip) / Filter (FilterChip) / Input (InputChip) / Suggestion (ChoiceChip)
- Every variant has an Elevated version (except InputChip)

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Chips Guide" frame in Pencil.
Draw everything inside this single "Chips Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/chips/overview

---

## Frame settings
- Name: "Chips Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Chips"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · chips"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/chips/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · Filter — to filter content by tag or category
  · Input — to show user input such as email recipients and tags
  · Suggestion — to suggest search completions or quick replies
  · Assist — to offer a smart action in the current context

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 4 variants side by side, gap 16px

  ┌─ Assist ──────────────────────┐
  │  height: 32dp                 │
  │  bg: Surface (transparent)    │
  │  border: 1dp, Outline Variant │
  │  corner: 8dp                  │
  │  leading icon: 18dp           │
  │  label: "Assist" (14sp)       │
  │  hpad: 8dp                    │
  └───────────────────────────────┘

  ┌─ Filter ──────────────────────────────┐
  │  height: 32dp                         │
  │  selected bg: Secondary Container     │
  │  unselected bg: Surface (transparent) │
  │  border: 1dp, Outline Variant         │
  │  corner: 8dp                          │
  │  showCheckmark: true (when selected)  │
  │  check icon: 18dp                     │
  │  label: "Filter" (14sp)               │
  └───────────────────────────────────────┘

  ┌─ Input ───────────────────────┐
  │  height: 32dp                 │
  │  bg: Surface (transparent)    │
  │  border: 1dp, Outline Variant │
  │  corner: 8dp                  │
  │  leading avatar: 24dp         │
  │  label: "Input" (14sp)        │
  │  trailing X: 18dp             │
  └───────────────────────────────┘

  ┌─ Suggestion ──────────────────────────┐
  │  height: 32dp                         │
  │  unselected bg: Surface (transparent) │
  │  selected bg: Primary Container       │
  │  border: 1dp, Outline Variant         │
  │  corner: 8dp                          │
  │  label: "Choice" (14sp)               │
  └───────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Filter Chip (selected) large and connect numbered labels:
  1. Container — height 32dp, corner 8dp, secondaryContainer background
  2. Leading icon / check — 18dp icon (onSecondaryContainer)
  3. Label — labelLarge (onSecondaryContainer selected / onSurface unselected)
  4. Trailing icon (optional) — X icon 18dp (InputChip, onSurface)
  5. State layer — hover/focus/pressed overlay

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property                  | Value                | Token                            |
  |---------------------------|----------------------|----------------------------------|
  | Height                    | 32 dp                | —                                |
  | Corner radius             | 8 dp                 | —                                |
  | Horizontal pad            | 8–16 dp              | —                                |
  | Icon size                 | 18 dp                | AppIconSize.sm                   |
  | Label TextStyle           | labelLarge           | textTheme.labelLarge             |
  | Border color (unselected) | outlineVariant       | colorScheme.outlineVariant       |
  | Filter selected bg        | secondaryContainer   | colorScheme.secondaryContainer   |
  | Filter selected text      | onSecondaryContainer | colorScheme.onSecondaryContainer |
  | Suggestion selected bg    | primaryContainer     | colorScheme.primaryContainer     |
  | Suggestion selected text  | onPrimaryContainer   | colorScheme.onPrimaryContainer   |
  | materialTapTargetSize     | shrinkWrap           | —                                |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Scrolling Chip row or Wrap │
  │  → Wrap + FilterChip        │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Wrap layout, several rows  │
  │  → Wrap + FilterChip        │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────────┐
  │  Hover, consider a filter panel │
  │  → Wrap + FilterChip            │
  └─────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Chips Guide" frame and register each one as a reusable component
- Lay the components out in rows, gap 16px within a row, 24px between rows:

  [Row 1 — Assist]

  Chips/Assist — smart action:
  · Component name: "Chips/Assist"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: transparent, border: Outline 1dp
  · leading icon: 18dp (On-Surface), label color: On-Surface (14sp)

  Chips/Assist/Elevated — Elevated style:
  · Component name: "Chips/Assist/Elevated"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: Surface Container Low, shadow: elevation 1dp
  · leading icon: 18dp, label color: On-Surface

  Chips/Assist/Disabled — disabled:
  · Component name: "Chips/Assist/Disabled"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: On-Surface opacity 12%, border: Outline opacity 12%
  · Label color: On-Surface opacity 38%

  [Row 2 — Filter]

  Chips/Filter — filter (unselected):
  · Component name: "Chips/Filter"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: transparent, border: Outline 1dp, label color: On-Surface

  Chips/Filter/Selected — filter (selected):
  · Component name: "Chips/Filter/Selected"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: Secondary Container, check icon: 18dp, On-Secondary-Container
  · Label color: On-Secondary-Container

  Chips/Filter/Elevated — Elevated filter (unselected):
  · Component name: "Chips/Filter/Elevated"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: Surface Container Low, shadow: elevation 1dp, label color: On-Surface

  Chips/Filter/Elevated/Selected — Elevated filter (selected):
  · Component name: "Chips/Filter/Elevated/Selected"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: Secondary Container, shadow: elevation 1dp
  · Check icon: 18dp, label color: On-Secondary-Container

  Chips/Filter/Disabled — disabled:
  · Component name: "Chips/Filter/Disabled"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: On-Surface opacity 12%, border: Outline opacity 12%
  · Label color: On-Surface opacity 38%

  [Row 3 — Input]

  Chips/Input — input tag:
  · Component name: "Chips/Input"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: transparent, border: Outline 1dp
  · leading avatar: 24dp, trailing X: 18dp, label color: On-Surface

  Chips/Input/Disabled — disabled:
  · Component name: "Chips/Input/Disabled"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: On-Surface opacity 12%, border: Outline opacity 12%
  · Label color: On-Surface opacity 38%

  [Row 4 — Suggestion]

  Chips/Suggestion — suggestion (unselected):
  · Component name: "Chips/Suggestion"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: transparent, border: Outline 1dp, label color: On-Surface

  Chips/Suggestion/Selected — suggestion (selected):
  · Component name: "Chips/Suggestion/Selected"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: Primary Container, border none
  · Label color: On-Primary-Container

  Chips/Suggestion/Elevated — Elevated suggestion:
  · Component name: "Chips/Suggestion/Elevated"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: Surface Container Low, shadow: elevation 1dp, label color: On-Surface

  Chips/Suggestion/Disabled — disabled:
  · Component name: "Chips/Suggestion/Disabled"
  · Height: 32dp, corner: 8dp, horizontal padding: 8dp
  · Background: On-Surface opacity 12%, border: Outline opacity 12%
  · Label color: On-Surface opacity 38%

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Assist
  ActionChip(label: Text('Assist'), onPressed: () {})
  ActionChip.elevated(label: Text('Assist'), onPressed: () {})

  // Filter (showCheckmark: true is the default)
  FilterChip(label: Text('Filter'), selected: false, onSelected: (v) {})
  FilterChip(label: Text('Filter'), selected: true, showCheckmark: true, onSelected: (v) {})
  FilterChip.elevated(label: Text('Filter'), selected: isSelected, onSelected: (v) {})

  // Input (no elevated version)
  InputChip(label: Text('Input'), onDeleted: () {})

  // Suggestion
  ChoiceChip(label: Text('Choice'), selected: false, onSelected: (v) {})
  ChoiceChip(label: Text('Choice'), selected: true, onSelected: (v) {})
  ChoiceChip.elevated(label: Text('Choice'), selected: isSelected, onSelected: (v) {})

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// FilterChip — M3 Filter
// selectedColor: SecondaryContainer (Filter only)
FilterChip(
  label: const Text('All'),
  selected: isSelected,
  showCheckmark: true,
  selectedColor: cs.secondaryContainer,
  checkmarkColor: cs.onSecondaryContainer,
  labelStyle: TextStyle(
    color: isSelected ? cs.onSecondaryContainer : cs.onSurface,
  ),
  shape: RoundedRectangleBorder(
    borderRadius: BorderRadius.circular(8.0), // AppRadius.xs
    side: BorderSide(
      color: isSelected ? Colors.transparent : cs.outline,
    ),
  ),
  materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
  onSelected: (v) => setState(() => isSelected = v),
)

// FilterChip.elevated — M3 Filter Elevated
FilterChip.elevated(
  label: const Text('All'),
  selected: isSelected,
  showCheckmark: true,
  selectedColor: cs.secondaryContainer,
  materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
  onSelected: (v) => setState(() => isSelected = v),
)

// ChoiceChip — M3 Suggestion
// ⚠️ selectedColor: PrimaryContainer (not SecondaryContainer!)
ChoiceChip(
  label: const Text('Suggestion'),
  selected: isSelected,
  selectedColor: cs.primaryContainer,
  labelStyle: TextStyle(
    color: isSelected ? cs.onPrimaryContainer : cs.onSurface,
  ),
  shape: RoundedRectangleBorder(
    borderRadius: BorderRadius.circular(8.0),
    side: BorderSide(
      color: isSelected ? Colors.transparent : cs.outline,
    ),
  ),
  materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
  onSelected: (v) => setState(() => isSelected = v),
)

// ActionChip — M3 Assist
ActionChip(
  label: const Text('Smart action'),
  avatar: Icon(Icons.auto_awesome, size: AppIconSize.sm), // 18dp
  shape: RoundedRectangleBorder(
    borderRadius: BorderRadius.circular(8.0),
    side: BorderSide(color: cs.outline),
  ),
  materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
  onPressed: () {},
)

// ActionChip.elevated — M3 Assist Elevated
ActionChip.elevated(
  label: const Text('Smart action'),
  avatar: Icon(Icons.auto_awesome, size: AppIconSize.sm),
  materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
  onPressed: () {},
)

// InputChip — M3 Input (removable tag)
// ⚠️ There is no InputChip.elevated()
InputChip(
  label: const Text('Flutter'),
  avatar: Icon(Icons.label, size: AppIconSize.sm), // 18dp
  deleteIcon: Icon(Icons.close, size: AppIconSize.sm), // 18dp
  shape: RoundedRectangleBorder(
    borderRadius: BorderRadius.circular(8.0),
    side: BorderSide(color: cs.outline),
  ),
  materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
  onDeleted: () {},
  onPressed: () {},
)

// Disabled — set the callback to null
ActionChip(label: Text('Disabled'), onPressed: null)
FilterChip(label: Text('Disabled'), selected: false, onSelected: null)
InputChip(label: Text('Disabled'), onDeleted: null, onPressed: null)
ChoiceChip(label: Text('Disabled'), selected: false, onSelected: null)
```
