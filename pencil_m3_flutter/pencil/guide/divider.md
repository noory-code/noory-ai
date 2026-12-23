# Divider

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/divider/overview |
| Guidelines | https://m3.material.io/components/divider/guidelines |
| Specs | https://m3.material.io/components/divider/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Horizontal | `Divider` |
| Vertical | `VerticalDivider` |

## When to use it

- To separate groups of content in a list or container
- To add a visible line when white space alone does not separate the groups
- To separate sections or groups, not individual items
- Between ListTiles, and between sections of a settings menu

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full-width Divider or inset Divider |
| Tablet (medium) | Same; separate columns with VerticalDivider in multi-column layouts |
| Desktop/Web (expanded) | VerticalDivider next to a side panel, Divider between sections |

## Variants

- **Horizontal** — horizontal divider
- **Vertical** — vertical divider

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Divider Guide" frame in Pencil.
Draw everything inside this single "Divider Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/divider/overview

---

## Frame settings
- Name: "Divider Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Divider"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · divider"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/divider/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To separate groups of content in a list or container
  · To add a visible line when white space alone does not separate the groups
  · Between sections of a settings menu, and between ListTiles

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 3 variants side by side, gap 24px

  ┌─ Full-width Divider ──────────────────────┐
  │  Width: 320dp                             │
  │  Height: 1dp                              │
  │  Color: Outline Variant (Outline Variant) │
  │  2 text list items, above and below       │
  └───────────────────────────────────────────┘

  ┌─ Inset Divider ──────────────────────────┐
  │  Width: 320dp (left 72dp inset)          │
  │  Height: 1dp                             │
  │  Color: Outline Variant                  │
  │  Space for a leading icon (48dp) + inset │
  └──────────────────────────────────────────┘

  ┌─ Vertical Divider ─────────────────┐
  │  Width: 1dp, height: 120dp         │
  │  Color: Outline Variant            │
  │  Content on both sides             │
  └────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Inset Divider large and connect numbered labels:
  1. Line — 1dp, Outline Variant color
  2. Inset start — left margin (72dp by default)
  3. Inset end — right margin (0 by default)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property                  | Horizontal (Divider)        | Vertical (VerticalDivider) | Token                      |
  |---------------------------|-----------------------------|----------------------------|----------------------------|
  | Thickness (visible line)  | 1 dp                        | 1 dp                       | —                          |
  | height / width (box size) | height: 16 dp (default)     | width: 16 dp (default)     | —                          |
  | Color                     | outlineVariant              | outlineVariant             | colorScheme.outlineVariant |
  | indent (start margin)     | 0 dp (full) / 72 dp (inset) | 0 dp                       | —                          |
  | endIndent (end margin)    | 0 dp                        | 0 dp                       | —                          |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Full-width or inset        │
  │  → Divider                  │
  └─────────────────────────────┘

  ┌─ Tablet / medium ────────────────┐
  │  VerticalDivider in multi-column │
  │  → VerticalDivider               │
  └──────────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Sets the side panel apart  │
  │  → VerticalDivider          │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Divider Guide" frame and register each one as a reusable component
- Place 3 components side by side, gap 24px:

  Divider/Full — full-width divider:
  · Component name: "Divider/Full"
  · Width: 360dp, thickness: 1dp
  · Color: Outline Variant

  Divider/Inset — indented divider:
  · Component name: "Divider/Inset"
  · Width: 360dp (72dp offset on the left), thickness: 1dp
  · Color: Outline Variant

  Divider/Vertical — vertical divider:
  · Component name: "Divider/Vertical"
  · Thickness: 1dp, height: depends on the context
  · Color: Outline Variant

  No states — shown in a single state only

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Horizontal — full width
  Divider(thickness: 1)

  // Horizontal — inset (aligned to ListTile icons)
  Divider(thickness: 1, indent: 72)

  // Vertical — separates columns in a Row (width=total horizontal space, thickness=line thickness)
  SizedBox(
    height: 24,
    child: VerticalDivider(width: 16, thickness: 1),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// [Divider parameters]
// height   — total vertical space the widget takes (default 16dp). Includes the space above and below the line. Not the line thickness.
// thickness — thickness of the visible line (default 0 → hairline)
// indent    — margin before the line (left)
// endIndent — margin after the line (right)
// color     — line color

// Full-width Divider — M3 default (colors come from the theme)
const Divider()

// Full-width Divider — explicit tokens
Divider(
  height: 1,        // the line only, no margin (tight layout)
  thickness: 1,
  color: cs.outlineVariant,
)

// Inset Divider — indented 72dp to clear the ListTile icon area
Divider(
  thickness: 1,
  indent: 72.0,     // left margin (icon width + padding)
  endIndent: 0,
  color: cs.outlineVariant,
)

// Middle Inset Divider — padding on both sides
Divider(
  thickness: 1,
  indent: AppSpacing.base,
  endIndent: AppSpacing.base,
  color: cs.outlineVariant,
)

// [VerticalDivider parameters]
// width     — total horizontal space the widget takes (default 16dp). Includes the space left and right of the line. Not the line thickness.
// thickness — thickness of the visible line (default 0 → hairline)
// indent    — margin before the line (top)
// endIndent — margin after the line (bottom)
// color     — line color

// Vertical Divider — separates columns in a Row (height limited by a SizedBox)
SizedBox(
  height: 24,  // match the IntrinsicHeight or Row height
  child: VerticalDivider(
    width: 16,        // total widget width (keeping the default is recommended)
    thickness: 1,     // thickness of the visible line
    color: cs.outlineVariant,
  ),
)

// Vertical Divider — IntrinsicHeight matches the parent height
IntrinsicHeight(
  child: Row(
    children: [
      Text('Left'),
      VerticalDivider(thickness: 1, color: cs.outlineVariant),
      Text('Right'),
    ],
  ),
)

// Vertical Divider — full-height line next to a side panel
VerticalDivider(
  width: 1,         // least space (tight in panel layouts)
  thickness: 1,
  color: cs.outlineVariant,
)
```
