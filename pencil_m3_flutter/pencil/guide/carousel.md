# Carousel

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/carousel/overview |
| Guidelines | https://m3.material.io/components/carousel/guidelines |
| Specs | https://m3.material.io/components/carousel/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Carousel | `CarouselView` (Flutter 3.24+) |
| Uncontained | `CarouselView` |
| Hero | `CarouselView` |

## When to use it

- To browse a collection of images, cards or media by scrolling horizontally
- For browsing-focused UI such as shopping, albums and recommendations
- When the items on both sides should peek in, unlike PageView
- To show a run of visual items inside a content feed

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Multi-browse or Uncontained Carousel |
| Tablet (medium) | Hero Carousel, or wider items |
| Desktop/Web (expanded) | Consider a grid layout instead, or a wide Hero Carousel |

## Variants

- **Multi-browse** — shows several items at once
- **Uncontained** — items run past the edges
- **Hero** — emphasizes one large item
- **Full-screen** — full-screen slides

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Carousel Guide" frame in Pencil.
Draw everything inside this single "Carousel Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/carousel/overview

---

## Frame settings
- Name: "Carousel Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Carousel"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · carousel"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/carousel/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To browse a collection of images, cards or media by scrolling horizontally
  · For browsing-focused UI such as shopping, albums and recommendations
  · When the items on both sides should peek in, unlike PageView

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 4 variants side by side, gap 16px

  ┌─ Multi-browse ─────────────────────────────────────┐
  │  Horizontal scroll area (width 360dp)              │
  │  3 small cards in a row                            │
  │  Each card: 100×100dp, corner 8dp                  │
  │  Background: Secondary Container (Secondary Cont.) │
  │  Card spacing: 8dp                                 │
  └────────────────────────────────────────────────────┘

  ┌─ Uncontained ──────────────────────────────┐
  │  Horizontal scroll, cards run off the edge │
  │  First card: 240dp, the rest peek in       │
  │  corner: 12dp                              │
  └────────────────────────────────────────────┘

  ┌─ Hero ────────────────────────────────────┐
  │  1 large card in the center (280dp)       │
  │  Small cards partly visible on both sides │
  │  corner: 16dp                             │
  └───────────────────────────────────────────┘

  ┌─ Full-screen ───────────────────────┐
  │  1 card fills the full screen width │
  │  360×480dp                          │
  │  corner: 0dp                        │
  └─────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Multi-browse Carousel large and connect numbered labels:
  1. Scroll container — horizontal scroll area, padding 12dp
  2. Item card — one card, corner radius, surfaceContainerLow background
  3. Item image — image inside the card (corners clipped with ClipRRect)
  4. Item label (optional) — card bottom text (titleSmall, onSurface)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property           | Multi-browse        | Hero                | Token                           |
  |--------------------|---------------------|---------------------|---------------------------------|
  | Item corner radius | 8 dp                | 16 dp               | AppRadius.xs / AppRadius.md     |
  | Item gap           | 8 dp                | 8 dp                | —                               |
  | Scroll direction   | Horizontal          | Horizontal          | —                               |
  | Visible items      | 3+                  | 1 (+ partial)       | —                               |
  | Item bg            | surfaceContainerLow | surfaceContainerLow | colorScheme.surfaceContainerLow |
  | Label TextStyle    | titleSmall          | titleSmall          | textTheme.titleSmall            |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ───────────┐
  │  Multi-browse or Uncontained │
  │  → CarouselView              │
  └──────────────────────────────┘

  ┌─ Tablet / medium ─────────────┐
  │  Hero Carousel or wider items │
  │  → CarouselView               │
  └───────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Grid layout or Hero        │
  │  → GridView or CarouselView │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Carousel Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  Carousel/Item/Unselected — unselected item:
  · Component name: "Carousel/Item/Unselected"
  · Size: 186×194dp, corner: 16dp
  · Background: Surface Container
  · Spacing: 8dp

  Carousel/Item/Selected — selected item:
  · Component name: "Carousel/Item/Selected"
  · Size: 272×194dp, corner: 16dp
  · Background: Surface Container


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  CarouselView(
    itemExtent: 200,
    children: [
      Container(color: Colors.purple[100]),
      Container(color: Colors.blue[100]),
      Container(color: Colors.green[100]),
    ],
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;
final tt = Theme.of(context).textTheme;

// Multi-browse Carousel — basic (Flutter 3.24+)
CarouselView(
  itemExtent: 200,
  itemSnapping: false,
  padding: EdgeInsets.symmetric(horizontal: AppSpacing.base),
  children: List.generate(5, (i) => ClipRRect(
    borderRadius: BorderRadius.circular(AppRadius.xs),  // 8dp
    child: Container(
      color: cs.surfaceContainerLow,
      alignment: Alignment.center,
      child: Text('Item $i', style: tt.titleSmall),
    ),
  )),
)

// Hero Carousel — emphasizes a single item (itemSnapping: true)
CarouselView(
  itemExtent: 300,
  shrinkExtent: 200,  // size the side items shrink to while scrolling
  itemSnapping: true,
  children: List.generate(3, (i) => ClipRRect(
    borderRadius: BorderRadius.circular(AppRadius.md),  // 16dp
    child: Stack(
      fit: StackFit.expand,
      children: [
        Container(color: cs.primaryContainer),
        Positioned(
          bottom: AppSpacing.base,
          left: AppSpacing.base,
          child: Text('Slide ${i + 1}', style: tt.titleMedium),
        ),
      ],
    ),
  )),
)

// CarouselController — programmatic control
final controller = CarouselController();
CarouselView(
  controller: controller,
  itemExtent: 200,
  children: [/* items */],
)
// Move to the second item (index 1)
ElevatedButton(
  onPressed: () => controller.animateToItem(1),
  child: const Text('Next'),
)
```
