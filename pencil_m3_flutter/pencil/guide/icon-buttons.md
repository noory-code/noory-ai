# Icon Buttons

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/icon-buttons/overview |
| Guidelines | https://m3.material.io/components/icon-buttons/guidelines |
| Specs | https://m3.material.io/components/icon-buttons/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Standard | `IconButton` |
| Filled | `IconButton.filled()` |
| Filled Tonal | `IconButton.filledTonal()` |
| Outlined | `IconButton.outlined()` |

## When to use it

- For secondary actions whose icon is clear without a label
- To show a toggled state, such as bookmark, like or share
- For compact actions in a toolbar, app bar or card
- If the icon's meaning is not obvious, add a Tooltip

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Keep a touch target of at least 48dp |
| Tablet (medium) | Same; toolbars may be denser |
| Desktop/Web (expanded) | Hover states required, always show a Tooltip |

## Variants

- **Standard** — no background, low emphasis
- **Filled** — filled background, high emphasis
- **Filled Tonal** — secondary color background, medium emphasis
- **Outlined** — border, medium emphasis

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Icon Buttons Guide" frame in Pencil.
Draw everything inside this single "Icon Buttons Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/icon-buttons/overview

---

## Frame settings
- Name: "Icon Buttons Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Icon Buttons"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · icon-buttons"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/icon-buttons/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · For secondary actions whose icon is clear without a label
  · To show a toggled state, such as bookmark or like
  · For compact actions in a toolbar, app bar or card

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 4 variants side by side, gap 20px

  ┌─ Standard ─────┐
  │  48×48dp touch │
  │  bg: none      │
  │  icon: 24dp    │
  │  (On-Surface-Variant)     │
  └─────────────────┘

  ┌─ Filled ───────┐
  │  40×40dp       │
  │  bg: Primary   │
  │  corner: full  │
  │  icon: 24dp    │
  │  (On-Primary)  │
  └─────────────────┘

  ┌─ Filled Tonal ─┐
  │  40×40dp       │
  │  bg: Secondary Container   │
  │  corner: full  │
  │  icon: 24dp    │
  │  (On-Secondary-Container) │
  └─────────────────┘

  ┌─ Outlined ─────┐
  │  40×40dp       │
  │  bg: none      │
  │  border: 1dp   │
  │  (Outline)     │
  │  corner: full  │
  │  icon: 24dp    │
  │  (On-Surface-Variant)     │
  └─────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Filled Icon Button large and connect numbered labels:
  1. Container — 40×40dp, corner full (circular), Primary background
  2. Icon — 24dp, On-Primary color
  3. State layer — hover/focus/pressed overlay (48×48dp touch area)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property          | Standard | Filled/Tonal/Outlined         |
  |-------------------|----------|-------------------------------|
  | Touch target      | 48 dp    | 48 dp                         |
  | Container size    | —        | 40 × 40 dp                    |
  | Corner radius     | —        | full (circular, CircleBorder) |
  | Icon size         | 24 dp    | 24 dp                         |
  | Border (outlined) | —        | 1 dp                          |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ─────────────┐
  │  Touch target of at least 48dp │
  │  → IconButton                  │
  └────────────────────────────────┘

  ┌─ Tablet / medium ─────────────┐
  │  Same; toolbars may be denser │
  │  → IconButton                 │
  └───────────────────────────────┘

  ┌─ Desktop / expanded ──────────────┐
  │  Hover required, always a Tooltip │
  │  → IconButton + Tooltip           │
  └───────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Icon Buttons Guide" frame and register each one as a reusable component
- Place 4 components side by side, gap 24px:

  IconButtons/Standard — background none:
  · Component name: "IconButtons/Standard"
  · Touch target: 48×48dp (container none)
  · Icon: 24dp, On-Surface-Variant

  IconButtons/Filled — filled background:
  · Component name: "IconButtons/Filled"
  · Container: 40×40dp, corner: full (circular)
  · Background: Primary, icon: 24dp, On-Primary

  IconButtons/FilledTonal — secondary background:
  · Component name: "IconButtons/FilledTonal"
  · Container: 40×40dp, corner: full (circular)
  · Background: Secondary Container, icon: 24dp, On-Secondary-Container

  IconButtons/Outlined — bordered:
  · Component name: "IconButtons/Outlined"
  · Container: 40×40dp, corner: full (circular)
  · Background: transparent, border: Outline 1dp, icon: 24dp, On-Surface-Variant


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  IconButton(icon: Icon(Icons.favorite), onPressed: () {})
  IconButton.filled(icon: Icon(Icons.favorite), onPressed: () {})
  IconButton.filledTonal(icon: Icon(Icons.favorite), onPressed: () {})
  IconButton.outlined(icon: Icon(Icons.favorite), onPressed: () {})

  // Toggle
  IconButton(
    isSelected: isSelected,
    icon: Icon(Icons.favorite_border),
    selectedIcon: Icon(Icons.favorite),
    onPressed: () => setState(() => isSelected = !isSelected),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// Standard — no background
IconButton(
  iconSize: AppIconSize.md, // 24dp
  icon: const Icon(Icons.favorite),
  color: cs.onSurfaceVariant,
  onPressed: () {},
)

// Filled — Primary background (circular)
IconButton.filled(
  iconSize: AppIconSize.md,
  icon: const Icon(Icons.favorite),
  onPressed: () {},
)

// Filled Tonal — Secondary Container background (circular)
IconButton.filledTonal(
  iconSize: AppIconSize.md,
  icon: const Icon(Icons.favorite),
  onPressed: () {},
)

// Outlined — border (circular)
IconButton.outlined(
  iconSize: AppIconSize.md,
  icon: const Icon(Icons.favorite),
  onPressed: () {},
)

// Toggle — isSelected + selectedIcon
IconButton.filled(
  isSelected: isSelected,
  icon: const Icon(Icons.favorite_border),
  selectedIcon: const Icon(Icons.favorite),
  onPressed: () => setState(() => isSelected = !isSelected),
)

// Disabled — onPressed: null
IconButton.filled(
  icon: const Icon(Icons.favorite),
  onPressed: null,
)
```
