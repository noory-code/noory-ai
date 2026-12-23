# Segmented Buttons

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/segmented-buttons/overview |
| Guidelines | https://m3.material.io/components/segmented-buttons/guidelines |
| Specs | https://m3.material.io/components/segmented-buttons/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Single select | `SegmentedButton<T>` |
| Multi-select | `SegmentedButton<T>` (multiSelectionEnabled: true) |

## When to use it

- To select one (or several) of 2–5 related options
- To switch views, such as the map type or the period of a chart
- To show choices more compactly than a RadioButton group
- For toggle-style UI where the selection shows on screen immediately

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full width, up to 5 segments |
| Tablet (medium) | Fixed width, can sit in a toolbar |
| Desktop/Web (expanded) | Same, with hover states |

## Variants

- **Single-select** — only one selected at a time
- **Multi-select** — several can be selected at once

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Segmented Buttons Guide" frame in Pencil.

Draw everything inside this single "Segmented Buttons Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)
Reference: https://m3.material.io/components/segmented-buttons/overview

---

## Frame settings
- Name: "Segmented Buttons Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Segmented Buttons"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · segmented-buttons"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/segmented-buttons/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To select one of 2–5 related options
  · To switch views, such as the map type or the period of a chart
  · To show choices more compactly than a RadioButton group

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Stack 2 variants vertically, gap 24px

  ┌─ Single-select (width 320dp) ──────────────────────────┐
  │  height: 40dp, border: 1dp Outline, corner: 20dp       │
  │  3 evenly spaced segments:                             │
  │  [Day (selected)]  [Week]  [Month]                     │
  │  selected: bg Secondary Container, check icon + label  │
  │  unselected: bg transparent, label only                │
  └────────────────────────────────────────────────────────┘

  ┌─ Multi-select (width 320dp) ────────────────────────┐
  │  height: 40dp, border: 1dp Outline, corner: 20dp    │
  │  4 segments:                                        │
  │  [Walk ✓]  [Ride ✓]  [Drive]  [Fly]                 │
  │  2 selected: bg Secondary Container + check icon    │
  │  unselected: transparent background                 │
  └─────────────────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Single-select (Day selected) large and connect numbered labels:
  1. Container — corner 20dp, outline border 1dp
  2. Selected segment — secondaryContainer background
  3. Check icon — 18dp, onSecondaryContainer
  4. Label — labelLarge (selected: onSecondaryContainer / unselected: onSurface)
  5. Segment dividers — 1dp, outline

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property        | Value                | Token                            |
  |-----------------|----------------------|----------------------------------|
  | Height          | 40 dp                | —                                |
  | Corner radius   | 20 dp (pill)         | —                                |
  | Border          | 1 dp                 | —                                |
  | Border color    | outline              | colorScheme.outline              |
  | Check icon size | 18 dp                | AppIconSize.sm                   |
  | Label TextStyle | labelLarge           | textTheme.labelLarge             |
  | Selected bg     | secondaryContainer   | colorScheme.secondaryContainer   |
  | Selected text   | onSecondaryContainer | colorScheme.onSecondaryContainer |
  | Unselected text | onSurface            | colorScheme.onSurface            |
  | Segment count   | 2–5                  | —                                |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ────────────┐
  │  Full width, up to 5 segments │
  │  → SegmentedButton            │
  └───────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Fixed width, in a toolbar  │
  │  → SegmentedButton          │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Same, with hover states    │
  │  → SegmentedButton          │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Segmented Buttons Guide" frame and register each one as a reusable component
- Place 3 components side by side, gap 24px:

  SegmentedButtons/2Segments — 2 segments:
  · Component name: "SegmentedButtons/2Segments"
  · Height: 40dp, width: 360dp, corner: 20dp
  · Border: Outline 1dp, segment dividers: Outline 1dp
  · Selected background: Secondary Container, text: On-Secondary-Container
  · Unselected text: On-Surface, check icon: 18dp

  SegmentedButtons/3Segments — 3 segments:
  · Component name: "SegmentedButtons/3Segments"
  · Same structure, 3 evenly spaced segments

  SegmentedButtons/4Segments — 4 segments:
  · Component name: "SegmentedButtons/4Segments"
  · Same structure, 4 evenly spaced segments


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  SegmentedButton<String>(
    segments: const [
      ButtonSegment(value: 'day', label: Text('Day')),
      ButtonSegment(value: 'week', label: Text('Week')),
      ButtonSegment(value: 'month', label: Text('Month')),
    ],
    selected: {_selected},
    onSelectionChanged: (Set<String> val) {
      setState(() => _selected = val.first);
    },
  )

  // Multi-select
  SegmentedButton<String>(
    multiSelectionEnabled: true,
    segments: [...],
    selected: _selectedSet,
    onSelectionChanged: (val) => setState(() => _selectedSet = val),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

// Single-select — basic (colors come from the theme)
SegmentedButton<String>(
  segments: const [
    ButtonSegment(value: 'day', label: Text('Day')),
    ButtonSegment(value: 'week', label: Text('Week')),
    ButtonSegment(value: 'month', label: Text('Month')),
  ],
  selected: {_selected},
  onSelectionChanged: (Set<String> val) {
    setState(() => _selected = val.first);
  },
)

// Segments with icon + label
SegmentedButton<String>(
  segments: const [
    ButtonSegment(
      value: 'list',
      icon: Icon(Icons.list),
      label: Text('List'),
    ),
    ButtonSegment(
      value: 'grid',
      icon: Icon(Icons.grid_view),
      label: Text('Grid'),
    ),
  ],
  selected: {_viewMode},
  onSelectionChanged: (val) => setState(() => _viewMode = val.first),
)

// Multi-select — several selected at once
SegmentedButton<String>(
  multiSelectionEnabled: true,
  segments: const [
    ButtonSegment(value: 'walk', label: Text('Walk')),
    ButtonSegment(value: 'ride', label: Text('Ride')),
    ButtonSegment(value: 'drive', label: Text('Drive')),
  ],
  selected: _selectedModes,
  onSelectionChanged: (val) => setState(() => _selectedModes = val),
)

// emptySelectionAllowed — everything can be deselected
SegmentedButton<String>(
  emptySelectionAllowed: true,
  segments: const [
    ButtonSegment(value: 'a', label: Text('A')),
    ButtonSegment(value: 'b', label: Text('B')),
  ],
  selected: _selected,
  onSelectionChanged: (val) => setState(() => _selected = val),
)

// Disabled segment
SegmentedButton<String>(
  segments: const [
    ButtonSegment(value: 'day', label: Text('Day')),
    ButtonSegment(value: 'week', label: Text('Week'), enabled: false),
  ],
  selected: {_selected},
  onSelectionChanged: (val) => setState(() => _selected = val.first),
)
```
