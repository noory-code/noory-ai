# Bottom App Bar

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/bottom-app-bar/overview |
| Guidelines | https://m3.material.io/components/bottom-app-bar/guidelines |
| Specs | https://m3.material.io/components/bottom-app-bar/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Standard | `BottomAppBar` |
| With FAB | `BottomAppBar` + `FloatingActionButton` |

## When to use it

- To place main actions and supporting icons at the bottom of the screen
- To emphasize a key action together with a `FloatingActionButton`
- To offer up to 4 icon actions on mobile (compact) screens
- To place a fixed bottom area with `Scaffold.bottomNavigationBar`

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Use a Bottom App Bar |
| Tablet (medium) | Keep it if needed, or consider moving the actions to a Top App Bar |
| Desktop/Web (expanded) | Avoid — move the actions to a Top App Bar or side panel |

## Variants

- **Standard** — icon buttons only
- **With FAB** — includes a FAB, end-anchored

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Bottom App Bar Guide" frame in Pencil.
Draw everything inside this single "Bottom App Bar Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/bottom-app-bar/overview

---

## Frame settings
- Name: "Bottom App Bar Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Bottom App Bar"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · bottom-app-bar"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/bottom-app-bar/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To place main actions and supporting icons at the bottom of the screen
  · To emphasize a key action together with a FloatingActionButton
  · To offer up to 4 icon actions on mobile

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 2 variants side by side, gap 24px

  ┌─ Standard ──────────────────────────────┐
  │  Width: 360dp, height: 80dp             │
  │  Background: Surface (Surface)          │
  │  4 icons in a row on the left           │
  │  Each icon: 24×24dp, On-Surface-Variant │
  │  Icon gap: 8dp, left padding: 16dp      │
  │  Label: "Standard"                      │
  └─────────────────────────────────────────┘

  ┌─ With FAB ──────────────────────────┐
  │  Width: 360dp, height: 80dp         │
  │  Background: Surface (Surface)      │
  │  3 icons in a row on the left       │
  │  FAB on the right: 56×56dp, Primary │
  │  FAB icon: + (white, 24dp)          │
  │  FAB corner radius: 16dp            │
  │  Label: "With FAB"                  │
  └─────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Standard Bottom App Bar large and connect numbered labels:
  1. Container — full width, height 80dp, surfaceContainer background
  2. Action icon — 24×24dp, onSurfaceVariant color
  3. FAB (optional) — 56×56dp, primaryContainer background, corner 16dp
  4. Top edge — 1dp divider, outlineVariant

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property       | Value              | Token                          |
  |----------------|--------------------|--------------------------------|
  | Height         | 80 dp              | —                              |
  | Icon size      | 24 dp              | AppIconSize.md                 |
  | FAB size       | 56 × 56 dp         | —                              |
  | FAB corner     | 16 dp              | —                              |
  | Horizontal pad | 16 dp              | AppSpacing.lg                  |
  | Icon spacing   | 8 dp               | —                              |
  | Container bg   | surfaceContainer   | colorScheme.surfaceContainer   |
  | Icon color     | onSurfaceVariant   | colorScheme.onSurfaceVariant   |
  | FAB bg         | primaryContainer   | colorScheme.primaryContainer   |
  | FAB icon color | onPrimaryContainer | colorScheme.onPrimaryContainer |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Use a Bottom App Bar       │
  │  → BottomAppBar             │
  └─────────────────────────────┘

  ┌─ Tablet / medium ─────────────┐
  │  Keep, or move to Top App Bar │
  │  → BottomAppBar (optional)    │
  └───────────────────────────────┘

  ┌─ Desktop / expanded ─────────┐
  │  Avoid; move to a side panel │
  │  → Use NavigationDrawer      │
  └──────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Bottom App Bar Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  BottomAppBar/Default — FAB none:
  · Component name: "BottomAppBar/Default"
  · Size: 360×80dp
  · Background: Surface Container
  · 4 icons (24dp, On-Surface-Variant) in a row on the left, horizontal padding 16dp, gap 8dp

  BottomAppBar/WithFAB — includes a FAB:
  · Component name: "BottomAppBar/WithFAB"
  · Size: 360×80dp
  · Background: Surface Container
  · 3 icons on the left, FAB (56×56dp, Primary Container, corner 16dp) at the right end


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  Scaffold(
    bottomNavigationBar: BottomAppBar(
      child: Row(children: [
        IconButton(icon: Icon(Icons.menu), onPressed: () {}),
        IconButton(icon: Icon(Icons.search), onPressed: () {}),
      ]),
    ),
    floatingActionButton: FloatingActionButton(
      onPressed: () {},
      child: Icon(Icons.add),
    ),
    floatingActionButtonLocation:
      FloatingActionButtonLocation.endContained,
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

Scaffold(
  bottomNavigationBar: BottomAppBar(
    color: cs.surfaceContainer,
    elevation: AppElevation.level0,
    padding: EdgeInsets.symmetric(horizontal: AppSpacing.lg), // 16dp
    child: Row(
      children: [
        IconButton(
          icon: Icon(Icons.menu, size: AppIconSize.md), // 24dp
          color: cs.onSurfaceVariant,
          onPressed: () {},
        ),
        IconButton(
          icon: Icon(Icons.search, size: AppIconSize.md), // 24dp
          color: cs.onSurfaceVariant,
          onPressed: () {},
        ),
        const Spacer(),
      ],
    ),
  ),
  floatingActionButton: FloatingActionButton(
    onPressed: () {},
    child: Icon(Icons.add, size: AppIconSize.md), // 24dp
  ),
  floatingActionButtonLocation: FloatingActionButtonLocation.endContained,
)
```
