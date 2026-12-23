# Elevation

## M3 links

| Page | URL |
|--------|-----|
| Elevation | https://m3.material.io/styles/elevation/overview |
| Tonal Color | https://m3.material.io/styles/elevation/applying-elevation |

## Token definitions (M3 Elevation, 5 levels)

| Token | Value | M3 level | Main components |
|------|-----|---------|--------------|
| $elevation/level0 | 0 dp | Level 0 | Default Surface (background) |
| $elevation/level1 | 1 dp | Level 1 | Card, NavigationDrawer |
| $elevation/level2 | 3 dp | Level 2 | FAB, Chip (selected), DropdownMenu |
| $elevation/level3 | 6 dp | Level 3 | FAB (pressed), NavigationBar |
| $elevation/level4 | 8 dp | Level 4 | Scrim behind a Dialog |
| $elevation/level5 | 12 dp | Level 5 | Dialog, BottomSheet, ModalSheet |

> M3 elevation uses a shadow and a tonal surface overlay (the Primary color at some opacity) together.

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to register the Design Token variables in Pencil and create the "Elevation Guide" frame.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/styles/elevation/overview

---

## Register variables (Variables)

First, register the variables below as type number under the "Design Tokens" theme > Default in the Variables panel of material-design-guide.lib.pen:

| Variable | Value |
|--------|-----|
| $elevation/level0 | 0 |
| $elevation/level1 | 1 |
| $elevation/level2 | 3 |
| $elevation/level3 | 6 |
| $elevation/level4 | 8 |
| $elevation/level5 | 12 |

---

## Frame settings
- Name: "Elevation Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Elevation"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · Shadow + Tonal Overlay"  (14px, On-Surface-Variant)
- Link: "m3.material.io/styles/elevation/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · Level 0 — background Surface (Scaffold background)
  · Level 1 — cards, NavigationDrawer (slightly raised)
  · Level 2 — FAB, dropdown menus, selected chips
  · Level 3 — NavigationBar, pressed FAB
  · Level 4 — scrim area behind a Dialog
  · Level 5 — Dialog, BottomSheet, Modal

---

## Section 3 — Level Scale
- Subheading: "Level Scale"  (20px, 600)
- Description: "M3 Elevation = Shadow dp + Primary Tonal Overlay"  (14px, On-Surface-Variant)
- 6 cards in a grid (2 columns × 3 rows), card size 120×120dp:

  Each card:
  - Background: Surface Container (gets lighter to show the Tonal Overlay)
  - Shadow: a dp shadow that matches the level (use Pencil's shadow feature)
  - Center text: "Level N"  (14px, bold, On-Surface)
  - Bottom text: "Ndp"  (12px, On-Surface-Variant)

  · Level 0 — 0dp, no shadow
  · Level 1 — 1dp
  · Level 2 — 3dp
  · Level 3 — 6dp
  · Level 4 — 8dp
  · Level 5 — 12dp

---

## Section 4 — Tonal Overlay explained
- Subheading: "Tonal Surface Overlay"  (20px, 600)
- Description box (background: Surface Container, radius 12dp, padding 16dp):
  "M3 does not show elevation with shadows alone.
  It also lays a translucent Primary overlay on Surface:
  the higher the elevation, the more Primary is mixed in.
  → Surface + Primary Tonal Overlay = Elevated Surface"

---

## Section 5 — Component Mapping
- Subheading: "Component Mapping"  (20px, 600)
- Table:
  | Level | Shadow | Component |
  |------|--------|---------|
  | Level 0 | 0 dp | Scaffold, Surface |
  | Level 1 | 1 dp | Card (default), NavigationDrawer |
  | Level 2 | 3 dp | FAB (resting), DropdownMenu, Chip (selected) |
  | Level 3 | 6 dp | FAB (hover), NavigationBar |
  | Level 4 | 8 dp | — (Scrim area) |
  | Level 5 | 12 dp | Dialog, BottomSheet, Modal |

---

## Section 6 — Flutter Usage
- Subheading: "Flutter Usage"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // AppElevation tokens (lib/src/tokens.dart)
  import 'package:<app>/src/design/<appname>_ui.dart';

  // Card
  Card(
    elevation: AppElevation.level1,  // 1dp
    color: Theme.of(context).colorScheme.surface,
    child: ...,
  )

  // FAB
  FloatingActionButton(
    elevation: AppElevation.level2,  // 3dp resting (M3 handles the pressed state)
    child: Icon(Icons.add),
  )

  // Dialog
  showDialog(
    context: context,
    builder: (_) => AlertDialog(
      elevation: AppElevation.level5, // 12dp
      backgroundColor: Theme.of(context).colorScheme.surface,
    ),
  )

  // Material widget
  Material(
    elevation: AppElevation.level3, // 6dp
    color: Theme.of(context).colorScheme.surface,
    child: ...,
  )
