# Badge

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/badges/overview |
| Guidelines | https://m3.material.io/components/badges/guidelines |
| Specs | https://m3.material.io/components/badges/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Small (dot) | `Badge` |
| Large (label) | `Badge(label: Text('3'))` |

## When to use it

- To show a notification count or status on an icon or navigation item
- To show a number of 1–4 characters, such as unread messages or items in a cart
- To draw attention to a button or icon (dot badge)

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Badge on NavigationBar items |
| Tablet (medium) | Badge on NavigationRail items |
| Desktop/Web (expanded) | Badge on NavigationDrawer items |

> The Badge itself does not change size. Only the navigation component it sits on changes with the screen size.

## Variants

- **Small** — a dot with no label; only shows that something is there
- **Large** — with a number or text label

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Badge Guide" frame in Pencil.
Draw everything inside this single "Badge Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/badges/overview

---

## Frame settings
- Name: "Badge Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Badge"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · badges"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/badges/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To show a notification count or status on an icon or navigation item
  · To show a number of 1–4 characters, such as unread messages or items in a cart
  · To draw attention to a button or icon (dot badge)

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 2 variants side by side, gap 24px

  ┌─ Small (Dot) ──────────────────────────────┐
  │  Gray icon (24×24dp), and at its top right │
  │  a 6dp-diameter circular dot               │
  │  Dot color: Error (Error)                  │
  │  Icon background: transparent              │
  │  Label: "Small · dot only"                 │
  └────────────────────────────────────────────┘

  ┌─ Large (Label) ─────────────────────────────┐
  │  Gray icon (24×24dp), and at its top right  │
  │  Pill-shaped badge (height 16dp)            │
  │  Badge background: Error (Error)            │
  │  Text: "3"  (11sp, white, center)           │
  │  Horizontal padding: 4dp, corner radius 8dp │
  │  Label: "Large · with number"               │
  └─────────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Large Badge large and connect numbered labels:
  1. Container — pill shape, Error, height 16dp, corner 8dp
  2. Label text — "3", 11sp, Surface, center
  3. Host icon — the badge sits at the icon's top right, offset (-4dp, -4dp)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property       | Small  | Large    |
  |----------------|--------|----------|
  | Size (dot)     | 6×6 dp | —        |
  | Height         | —      | 16 dp    |
  | Min width      | —      | 16 dp    |
  | Corner radius  | 3 dp   | 8 dp     |
  | Label font     | —      | 11sp     |
  | Horizontal pad | —      | 4 dp     |
  | Color (bg)     | Error  | Error    |
  | Color (label)  | —      | On-Error |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ────────────┐
  │  Badge on NavigationBar icons │
  │  → NavigationBar + Badge      │
  └───────────────────────────────┘

  ┌─ Tablet / medium ──────────────┐
  │  Badge on NavigationRail icons │
  │  → NavigationRail + Badge      │
  └────────────────────────────────┘

  ┌─ Desktop / expanded ─────────────┐
  │  Badge on NavigationDrawer items │
  │  → NavigationDrawer + Badge      │
  └──────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the 2 components below inside this "Badge Guide" frame and register each one as a reusable component
- Side by side, gap 24px

  Badge/Small:
  · 6dp-diameter circle, fill: Error
  · Component name: "Badge/Small"

  Badge/Large:
  · Pill shape: height 16dp, min-width 16dp, corner radius 8dp, fill: Error
  · "3" text inside (11sp, On-Error, center), horizontal padding 4dp
  · Component name: "Badge/Large"

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Small badge (dot)
  Badge(child: Icon(Icons.notifications))

  // Large badge (label)
  Badge(
    label: Text('3'),
    child: Icon(Icons.shopping_cart),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// Small badge (dot) — a dot on the notification icon
Badge(
  child: Icon(
    Icons.notifications,
    size: AppIconSize.base, // 20dp
    color: cs.onSurfaceVariant,
  ),
)

// Large badge (label) — item count on the cart
Badge(
  label: Text('3'),
  backgroundColor: cs.error,
  textColor: cs.onError,
  child: Icon(
    Icons.shopping_cart,
    size: AppIconSize.base, // 20dp
  ),
)
```
