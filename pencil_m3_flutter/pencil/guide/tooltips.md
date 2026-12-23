# Tooltips

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/tooltips/overview |
| Guidelines | https://m3.material.io/components/tooltips/guidelines |
| Specs | https://m3.material.io/components/tooltips/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Plain tooltip | `Tooltip` |
| Rich tooltip | `Tooltip` (richMessage parameter) |

## When to use it

- To explain a UI element that has no label, such as an icon button
- To give a hint on long press or when the pointer is over an element
- To give context briefly, in one sentence or less
- Only for optional extra help (use a label for essential information)

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Shown on long press (500ms) |
| Tablet (medium) | Long press or hover |
| Desktop/Web (expanded) | **Always show a Tooltip on hover** — required (mouse environment) |

> On desktop and web, every icon button must have a Tooltip.

## Variants

- **Plain** — short text tooltip
- **Rich** — extended tooltip that can hold a title, body and buttons

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Tooltips Guide" frame in Pencil.

Draw everything inside this single "Tooltips Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)
Reference: https://m3.material.io/components/tooltips/overview

---

## Frame settings
- Name: "Tooltips Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Tooltips"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · tooltips"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/tooltips/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To explain a UI element that has no label, such as an icon button
  · To give a hint on long press or when the pointer is over an element
  · To give context briefly, in one sentence or less

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 2 variants side by side, gap 32px

  ┌─ Plain Tooltip ───────────────────────────┐
  │  Show the tooltip above an icon button    │
  │  tooltip box: corner 4dp                  │
  │  Background: Inverse Surface              │
  │  Text: "Add to favorites"                 │
  │  (12sp, Inverse On-Surface)               │
  │  hpad: 8dp, vpad: 4dp                     │
  │  Arrow: triangle pointing down (optional) │
  └───────────────────────────────────────────┘

  ┌─ Rich Tooltip ─────────────────────────┐
  │  Wide tooltip box (max 240dp)          │
  │  Background: Surface Container High    │
  │  corner: 4dp, shadow: dp2              │
  │  Title: "Title" (14sp bold)            │
  │  Body: description text (12sp)         │
  │  Bottom button: "Learn more" (TextBtn) │
  └────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Plain Tooltip large and connect numbered labels:
  1. Container — corner 4dp, inverseSurface background
  2. Label text — bodySmall (onInverseSurface)
  3. Caret (optional) — triangular arrow

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property           | Plain            | Rich                   | Token (Plain)                |
  |--------------------|------------------|------------------------|------------------------------|
  | Max width          | 200 dp           | 320 dp                 | —                            |
  | Corner radius      | 4 dp             | 4 dp                   | —                            |
  | Vertical padding   | 4 dp             | 12 dp                  | —                            |
  | Horizontal padding | 8 dp             | 16 dp                  | —                            |
  | Label TextStyle    | bodySmall        | bodySmall / titleSmall | textTheme.bodySmall          |
  | Container bg       | inverseSurface   | surfaceContainerHigh   | colorScheme.inverseSurface   |
  | Label color        | onInverseSurface | onSurface              | colorScheme.onInverseSurface |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ───────────┐
  │  Shown on long press (500ms) │
  │  → Tooltip                   │
  └──────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Long press or hover        │
  │  → Tooltip                  │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ──────────────┐
  │  Always shown on hover (required) │
  │  → Tooltip                        │
  └───────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Tooltips Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  Tooltips/Plain — text only:
  · Component name: "Tooltips/Plain"
  · Max width: 200dp, min height: 24dp
  · Background: Inverse Surface, corner 4dp
  · Text: 12sp, Inverse On-Surface
  · Horizontal padding: 8dp, vertical padding: 4dp
  · Elevation Level 1

  Tooltips/Rich — title + body + button:
  · Component name: "Tooltips/Rich"
  · Max width: 320dp
  · Background: Surface Container, corner 12dp
  · Title: 14sp bold, On-Surface
  · Body: 12sp, On-Surface-Variant
  · Action button: TextButton, bottom
  · Elevation Level 2


  No states — shown in a single state only

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  // Plain tooltip
  Tooltip(
    message: 'Add to favorites',
    child: IconButton(icon: Icon(Icons.favorite), onPressed: () {}),
  )

  // Rich tooltip
  Tooltip(
    richMessage: WidgetSpan(child: Column(children: [
      Text('Title', style: TextStyle(fontWeight: FontWeight.bold)),
      Text('Description text here'),
    ])),
    child: IconButton(icon: Icon(Icons.info), onPressed: () {}),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// Plain Tooltip
Tooltip(
  message: 'Add to favorites',
  preferBelow: false,
  decoration: BoxDecoration(
    color: cs.inverseSurface,
    borderRadius: BorderRadius.circular(AppRadius.xs), // 8dp
  ),
  padding: EdgeInsets.symmetric(
    horizontal: AppSpacing.sm, // 4dp
    vertical: AppSpacing.xs,  // 2dp
  ),
  textStyle: Theme.of(context).textTheme.labelSmall?.copyWith(
    color: cs.onInverseSurface,
  ),
  child: IconButton(
    icon: Icon(Icons.favorite_border),
    onPressed: () {},
  ),
),

// Rich Tooltip
Tooltip(
  richMessage: TextSpan(children: [
    TextSpan(
      text: 'Learn more\n',
      style: Theme.of(context).textTheme.labelMedium?.copyWith(
        color: cs.onSurface,
        fontWeight: FontWeight.bold,
      ),
    ),
    TextSpan(text: 'The details appear here.'),
  ]),
  child: IconButton(icon: Icon(Icons.info_outline), onPressed: () {}),
)
```
