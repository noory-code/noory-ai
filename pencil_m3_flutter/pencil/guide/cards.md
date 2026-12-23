# Cards

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/cards/overview |
| Guidelines | https://m3.material.io/components/cards/guidelines |
| Specs | https://m3.material.io/components/cards/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Elevated | `Card` |
| Filled | `Card.filled()` |
| Outlined | `Card.outlined()` |

## When to use it

- To group related information and set it apart visually
- To show structured content such as albums, contacts and places
- When you need a touch target that opens a detail screen on tap/click
- To separate individual items in a list visually

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full-width cards in a vertical list |
| Tablet (medium) | 2-column grid |
| Desktop/Web (expanded) | Grid of 3 or more columns, preferably with a fixed max width |

## Variants

- **Elevated** — raised by a shadow, the default
- **Filled** — filled background, no shadow
- **Outlined** — set apart by a border, no background

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Cards Guide" frame in Pencil.
Draw everything inside this single "Cards Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/cards/overview

---

## Frame settings
- Name: "Cards Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Cards"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · cards"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/cards/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To group related information and set it apart visually
  · To show structured content such as albums, contacts and places
  · When you need a touch target that opens a detail screen on tap/click

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 3 variants side by side, gap 24px

  ┌─ Elevated ──────────────────────────┐
  │  Width: 200dp, height: 120dp        │
  │  Background: Surface (Surface)      │
  │  shadow: dp1 (elevation 1)          │
  │  corner radius: 12dp                │
  │  Contents: title(14sp) + body(12sp) │
  │  Padding: 16dp                      │
  └─────────────────────────────────────┘

  ┌─ Filled ─────────────────────────────┐
  │  Width: 200dp, height: 120dp         │
  │  Background: surfaceContainerHighest │
  │  shadow: none                        │
  │  corner radius: 12dp                 │
  │  Contents: title(14sp) + body(12sp)  │
  │  Padding: 16dp                       │
  └──────────────────────────────────────┘

  ┌─ Outlined ──────────────────────────────┐
  │  Width: 200dp, height: 120dp            │
  │  Background: Surface (Surface)          │
  │  border: 1dp, Outline Variant (Outline) │
  │  shadow: none                           │
  │  corner radius: 12dp                    │
  │  Contents: title(14sp) + body(12sp)     │
  │  Padding: 16dp                          │
  └─────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Elevated Card large and connect numbered labels:
  1. Container — corner 12dp, Surface background, elevation 1
  2. Thumbnail / media area (optional) — image area at the top
  3. Header — title text (14sp, bold)
  4. Subhead — subtitle text (12sp)
  5. Body text — body copy (12sp, On-Surface-Variant)
  6. Action area (optional) — buttons or icons

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property             | Value                   |
  |----------------------|-------------------------|
  | Corner radius        | 12 dp                   |
  | Padding              | 16 dp                   |
  | Elevation (Elevated) | dp1                     |
  | Border (Outlined)    | 1 dp                    |
  | Color (Elevated)     | Surface                 |
  | Color (Filled)       | surfaceContainerHighest |
  | Color (Outlined)     | Surface                 |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Full width, vertical list  │
  │  → Card (full width)        │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  2-column grid              │
  │  → Card in GridView         │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  3+ column grid, max width  │
  │  → Card in GridView         │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Cards Guide" frame and register each one as a reusable component
- Place 3 components side by side, gap 24px:

  Cards/Elevated — shadow card:
  · Component name: "Cards/Elevated"
  · Width: 360dp, corner: 12dp, padding: 16dp
  · Background: Surface Container Low, Elevation: Level 1
  · Contents: headline (14sp bold) + supportingText (12sp, On-Surface-Variant)

  Cards/Filled — filled card:
  · Component name: "Cards/Filled"
  · Width: 360dp, corner: 12dp, padding: 16dp
  · Background: Surface Container Highest, Elevation: 0

  Cards/Outlined — border card:
  · Component name: "Cards/Outlined"
  · Width: 360dp, corner: 12dp, padding: 16dp
  · Background: Surface, border: Outline Variant 1dp


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Elevated (default)
  Card(child: Padding(
    padding: EdgeInsets.all(16),
    child: Text('Content'),
  ))

  // Filled
  Card.filled(child: Padding(...))

  // Outlined
  Card.outlined(child: Padding(...))

---

## Flutter Usage

> With `AppTheme` applied, `Card` takes its color and elevation from `colorScheme`.
> Set `color` or `elevation` yourself only to **customize** away from the defaults.

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

// Basic — colors come from the theme
Card(
  child: Padding(
    padding: EdgeInsets.all(AppSpacing.base), // 12dp
    child: Text('Card content'),
  ),
)

// Customized — when you must set the color/elevation yourself
final cs = Theme.of(context).colorScheme;
final tt = Theme.of(context).textTheme;

// Elevated Card (default)
Card(
  elevation: AppElevation.level1, // 1dp
  color: cs.surfaceContainerLow,
  shape: RoundedRectangleBorder(
    borderRadius: BorderRadius.circular(AppRadius.md), // 16dp
  ),
  child: Padding(
    padding: EdgeInsets.all(AppSpacing.base), // 12dp
    child: Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text('Card title', style: tt.titleMedium),
        SizedBox(height: AppSpacing.sm), // 4dp
        Text('Supporting text', style: tt.bodyMedium?.copyWith(
          color: cs.onSurfaceVariant,
        )),
      ],
    ),
  ),
)

// Outlined Card
Card.outlined(
  child: Padding(
    padding: EdgeInsets.all(AppSpacing.base), // 12dp
    child: Text('Outlined', style: tt.bodyMedium),
  ),
)
```
