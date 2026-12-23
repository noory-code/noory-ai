# Border Radius

## M3 links

| Page | URL |
|--------|-----|
| Shape | https://m3.material.io/styles/shape/overview |
| Shape Scale | https://m3.material.io/styles/shape/shape-scale-tokens |

## Token definitions (M3 Shape Scale)

| Token | Value | M3 Shape role |
|------|-----|--------------|
| $radius/none | 0 dp | shape/none — square corners (DataTable, etc.) |
| $radius/xs | 8 dp | shape/extra-small — small chips, input fields |
| $radius/sm | 12 dp | shape/small — small cards, menus |
| $radius/md | 16 dp | shape/medium — cards, Dialog |
| $radius/lg | 20 dp | shape/large — BottomSheet, Drawer |
| $radius/xl | 28 dp | shape/extra-large — FAB, large cards |
| $radius/full | 9999 dp | shape/full — pill shape (buttons, Chip, extended FAB) |

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to register the Design Token variables in Pencil and create the "Border Radius Guide" frame.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/styles/shape/overview

---

## Register variables (Variables)

First, register the variables below as type number under the "Design Tokens" theme > Default in the Variables panel of material-design-guide.lib.pen. If they are already registered, check their values and correct any that differ from the table:

| Variable | Value |
|--------|-----|
| $radius/none | 0 |
| $radius/xs | 8 |
| $radius/sm | 12 |
| $radius/md | 16 |
| $radius/lg | 20 |
| $radius/xl | 28 |
| $radius/full | 9999 |

---

## Frame settings
- Name: "Border Radius Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Border Radius"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · Shape Scale"  (14px, On-Surface-Variant)
- Link: "m3.material.io/styles/shape/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · none (0dp) — DataTable, square-cornered image thumbnails
  · xs (8dp) — small chips, tooltips, input fields
  · sm (12dp) — small cards, menus, snackbars
  · md (16dp) — cards, Dialog, notifications
  · lg (20dp) — BottomSheet, side Drawer
  · xl (28dp) — FAB, large cards
  · full (pill) — buttons, Chip, Extended FAB

---

## Section 3 — Shape Scale
- Subheading: "Shape Scale"  (20px, 600)
- 7 rectangles in a horizontal row, gap 16px:
  Each rectangle is 80×80dp

  ┌─ none ──┐   ┌─ xs ────┐   ┌─ sm ────┐   ┌─ md ────┐
  │ 0dp     │   │ r=8dp   │   │ r=12dp  │   │ r=16dp  │
  │ bg:     │   │ bg:     │   │ bg:     │   │ bg:     │
  │ Primary │   │ Primary │   │ Primary │   │ Primary │
  │ Container│  │ Container│  │ Container│  │ Container│
  └─────────┘   └─────────┘   └─────────┘   └─────────┘

  ┌─ lg ────┐   ┌─ xl ────┐   ┌─── full ────────────────┐
  │ r=20dp  │   │ r=28dp  │   │      pill shape          │
  │ bg:     │   │ bg:     │   │   bg: Primary Container  │
  │ Primary │   │ Primary │   └─────────────────────────┘
  │ Container│  │ Container│
  └─────────┘   └─────────┘

  Draw full as an 80×32dp horizontal pill (radius=9999)
  Below each rectangle: token name (12px, On-Surface-Variant) + value (12px, Primary)

---

## Section 4 — Component Mapping
- Subheading: "Component Mapping"  (20px, 600)
- Table:
  | Shape | Value | Component |
  |-------|-----|---------|
  | none | 0 dp | DataTable, ImageTile |
  | extra-small | 8 dp | Chip (small), Tooltip |
  | small | 12 dp | Card (small), Menu, Snackbar |
  | medium | 16 dp | Card, Dialog, Alert |
  | large | 20 dp | BottomSheet, NavigationDrawer |
  | extra-large | 28 dp | FAB, LargeCard |
  | full | pill | Button, Chip, ExtendedFAB |

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Token | Value | M3 Shape Token |
  |------|-----|----------------|
  | $radius/none | 0 dp | shape.none |
  | $radius/xs | 8 dp | shape.extra-small |
  | $radius/sm | 12 dp | shape.small |
  | $radius/md | 16 dp | shape.medium |
  | $radius/lg | 20 dp | shape.large |
  | $radius/xl | 28 dp | shape.extra-large |
  | $radius/full | 9999 dp | shape.full (pill) |

---

## Section 6 — Flutter Usage
- Subheading: "Flutter Usage"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // AppRadius tokens (lib/src/tokens.dart)
  import 'package:<app>/src/design/<appname>_ui.dart';

  // BorderRadius
  BorderRadius.circular(AppRadius.none)  // 0dp
  BorderRadius.circular(AppRadius.xs)    // 8dp
  BorderRadius.circular(AppRadius.sm)    // 12dp
  BorderRadius.circular(AppRadius.md)    // 16dp
  BorderRadius.circular(AppRadius.lg)    // 20dp
  BorderRadius.circular(AppRadius.xl)    // 28dp
  BorderRadius.circular(AppRadius.full)  // pill (9999dp)

  // BoxDecoration with colorScheme
  decoration: BoxDecoration(
    borderRadius: BorderRadius.circular(AppRadius.md), // Card
    color: Theme.of(context).colorScheme.primaryContainer,
  )

  // RoundedRectangleBorder (buttons, FAB)
  shape: RoundedRectangleBorder(
    borderRadius: BorderRadius.circular(AppRadius.full), // Button — pill
  )

