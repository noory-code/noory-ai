# Floating Action Button

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/floating-action-button/overview |
| Guidelines | https://m3.material.io/components/floating-action-button/guidelines |
| Specs | https://m3.material.io/components/floating-action-button/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| FAB (standard) | `FloatingActionButton` |
| Small FAB | `FloatingActionButton.small()` |
| Large FAB | `FloatingActionButton.large()` |
| Extended FAB | `FloatingActionButton.extended()` |

## When to use it

- To emphasize the single most important, most used action on a screen
- For actions that create content, such as writing, adding or taking a photo
- For a key action that must stay reachable while scrolling
- Only one per screen (avoid more)

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | FAB or Extended FAB at the bottom right |
| Tablet (medium) | Extended FAB (with a label); can sit above the NavigationRail |
| Desktop/Web (expanded) | Extended FAB, fixed to the side or inside the content area |

> On tablet and desktop, use an Extended FAB (with a text label) to make the action clear.

## Variants

- **FAB** — standard size (56dp)
- **Small FAB** — small size (40dp)
- **Large FAB** — large size (96dp)
- **Extended FAB** — icon + text label

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Floating Action Button Guide" frame in Pencil.
Draw everything inside this single "Floating Action Button Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/floating-action-button/overview

---

## Frame settings
- Name: "Floating Action Button Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Floating Action Button"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · floating-action-button"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/floating-action-button/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To emphasize the single most important, most used action on a screen
  · For actions that create content, such as writing, adding or taking a photo
  · For a key action that must stay reachable while scrolling

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 4 variants side by side, gap 20px

  ┌─ FAB (Standard) ────────┐
  │  56×56dp                │
  │  bg: Primary Container  │
  │  (Primary Cont.)        │
  │  corner: 16dp           │
  │  shadow: level 3        │
  │  + icon 24dp            │
  │  (On-Primary-Container) │
  └─────────────────────────┘

  ┌─ Small FAB ────────────┐
  │  40×40dp               │
  │  bg: Primary Container │
  │  corner: 12dp          │
  │  shadow: level 3       │
  │  + icon 24dp           │
  └────────────────────────┘

  ┌─ Large FAB ────────────┐
  │  96×96dp               │
  │  bg: Primary Container │
  │  corner: 28dp          │
  │  shadow: level 3       │
  │  + icon 36dp           │
  └────────────────────────┘

  ┌─ Extended FAB ────────────────┐
  │  height: 56dp                 │
  │  bg: Primary Container        │
  │  corner: 16dp                 │
  │  shadow: level 3              │
  │  leading: + icon 24dp         │
  │  label: "New message"         │
  │  (14sp, On-Primary-Container) │
  │  hpad: 16dp                   │
  └───────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Extended FAB large and connect numbered labels:
  1. Container — Primary Container background, corner 16dp, elevation 3
  2. Icon — 24dp, On-Primary-Container
  3. Label — 14sp, On-Primary-Container (Extended only)
  4. Shadow — elevation 3 (dp3)
  5. State layer — hover/pressed overlay

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property              | Small | FAB  | Large | Extended |
  |------------------|-------|------|-------|----------|
  | Size             | 40dp  | 56dp | 96dp  | 56dp H   |
  | Corner radius    | 12dp  | 16dp | 28dp  | 16dp     |
  | Icon size        | 24dp  | 24dp | 36dp  | 24dp     |
  | Elevation        | dp3   | dp3  | dp3   | dp3      |
  | Color            | Primary Container for all |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ─────────────────┐
  │  FAB or Extended FAB, bottom right │
  │  → FloatingActionButton            │
  └────────────────────────────────────┘

  ┌─ Tablet / medium ────────────────┐
  │  Extended FAB, above NavRail     │
  │  → FloatingActionButton.extended │
  └──────────────────────────────────┘

  ┌─ Desktop / expanded ─────────────┐
  │  Extended FAB, fixed to the side │
  │  → FloatingActionButton.extended │
  └──────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Floating Action Button Guide" frame and register each one as a reusable component
- Place 4 components side by side, gap 24px:

  FAB/Small — small:
  · Component name: "FAB/Small"
  · Size: 40×40dp, corner: 12dp
  · Background: Primary Container, icon: 24dp, On-Primary-Container
  · Elevation: Level 3

  FAB/Default — standard:
  · Component name: "FAB/Default"
  · Size: 56×56dp, corner: 16dp
  · Background: Primary Container, icon: 24dp, On-Primary-Container
  · Elevation: Level 3

  FAB/Large — large:
  · Component name: "FAB/Large"
  · Size: 96×96dp, corner: 28dp
  · Background: Primary Container, icon: 36dp, On-Primary-Container
  · Elevation: Level 3

  FAB/Extended — with text:
  · Component name: "FAB/Extended"
  · Height: 56dp, variable width, corner: 16dp
  · Background: Primary Container, leading icon 24dp + label 14sp, On-Primary-Container
  · Horizontal padding: 16dp, Elevation: Level 3


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  FloatingActionButton(onPressed: () {}, child: Icon(Icons.add))
  FloatingActionButton.small(onPressed: () {}, child: Icon(Icons.add))
  FloatingActionButton.large(onPressed: () {}, child: Icon(Icons.add))
  FloatingActionButton.extended(
    onPressed: () {},
    icon: Icon(Icons.edit),
    label: Text('New message'),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// Standard FAB — Primary (default)
FloatingActionButton(
  elevation: AppElevation.level2,          // 3dp resting
  highlightElevation: AppElevation.level3, // 6dp pressed
  backgroundColor: cs.primaryContainer,
  foregroundColor: cs.onPrimaryContainer,
  shape: RoundedRectangleBorder(
    borderRadius: BorderRadius.circular(AppRadius.md), // 16dp
  ),
  onPressed: () {},
  child: Icon(Icons.add, size: AppIconSize.md), // 24dp
)

// Small FAB
FloatingActionButton.small(
  elevation: AppElevation.level2,
  highlightElevation: AppElevation.level3,
  backgroundColor: cs.primaryContainer,
  foregroundColor: cs.onPrimaryContainer,
  shape: RoundedRectangleBorder(
    borderRadius: BorderRadius.circular(AppRadius.sm), // 12dp
  ),
  onPressed: () {},
  child: Icon(Icons.add, size: AppIconSize.md),
)

// Large FAB
FloatingActionButton.large(
  elevation: AppElevation.level2,
  highlightElevation: AppElevation.level3,
  backgroundColor: cs.primaryContainer,
  foregroundColor: cs.onPrimaryContainer,
  shape: RoundedRectangleBorder(
    borderRadius: BorderRadius.circular(AppRadius.xl), // 28dp
  ),
  onPressed: () {},
  child: Icon(Icons.add, size: AppIconSize.lg), // 36dp
)

// Extended FAB
FloatingActionButton.extended(
  elevation: AppElevation.level2,
  highlightElevation: AppElevation.level3,
  backgroundColor: cs.primaryContainer,
  foregroundColor: cs.onPrimaryContainer,
  shape: RoundedRectangleBorder(
    borderRadius: BorderRadius.circular(AppRadius.md), // 16dp
  ),
  onPressed: () {},
  icon: Icon(Icons.add, size: AppIconSize.md),
  label: const Text('Add'),
)

// FAB color variants — Secondary / Tertiary / Surface
FloatingActionButton(
  backgroundColor: cs.secondaryContainer, // Secondary variant
  foregroundColor: cs.onSecondaryContainer,
  onPressed: () {},
  child: const Icon(Icons.edit),
)
FloatingActionButton(
  backgroundColor: cs.tertiaryContainer,  // Tertiary variant
  foregroundColor: cs.onTertiaryContainer,
  onPressed: () {},
  child: const Icon(Icons.star),
)
FloatingActionButton(
  backgroundColor: cs.surface,            // Surface variant
  foregroundColor: cs.primary,
  onPressed: () {},
  child: const Icon(Icons.add),
)
```
