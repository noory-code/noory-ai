# Progress Indicators

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/progress-indicators/overview |
| Guidelines | https://m3.material.io/components/progress-indicators/guidelines |
| Specs | https://m3.material.io/components/progress-indicators/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Linear | `LinearProgressIndicator` |
| Circular | `CircularProgressIndicator` |
| Determinate | pass value: 0.0~1.0 |
| Indeterminate | value: null (default) |

## When to use it

- Linear for work whose progress is known, such as a file upload or download
- Circular indeterminate when you cannot tell how long loading takes
- To show page loading across the full width at the top of the screen
- A small circular indicator in place of a button or icon

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Circular (full-screen loading), Linear (above the content) |
| Tablet (medium) | Same |
| Desktop/Web (expanded) | Linear (top bar), Circular (loading in one area) |

## Variants

- **Linear determinate** — progress bar
- **Linear indeterminate** — animated bar
- **Circular determinate** — circular progress
- **Circular indeterminate** — spinner

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Progress Indicators Guide" frame in Pencil.
Draw everything inside this single "Progress Indicators Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/progress-indicators/overview

---

## Frame settings
- Name: "Progress Indicators Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Progress Indicators"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · progress-indicators"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/progress-indicators/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · Linear for work whose progress is known, such as a file upload or download
  · Circular indeterminate when you cannot tell how long loading takes
  · To show page loading across the full width at the top of the screen

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 4 variants (2 Linear stacked, 2 Circular side by side)

  Linear — 2, each at full width:

  ┌─ Linear Determinate (width 320dp) ──────────────────────────────┐
  │  track: 4dp high, bg: Secondary Container (Secondary Container) │
  │  indicator: 60% filled, Primary (Primary)                       │
  │  cap at both ends: rounded                                      │
  └─────────────────────────────────────────────────────────────────┘

  ┌─ Linear Indeterminate (width 320dp) ──────────────┐
  │  track: 4dp high, bg: Secondary Container         │
  │  indicator: show the animation (draw it wavy)     │
  │  (mark "animating" with an arrow)                 │
  └───────────────────────────────────────────────────┘

  Circular — 2 side by side:

  ┌─ Circular Determinate ─────┐   ┌─ Circular Indeterminate ──┐
  │  Diameter: 48dp            │   │  Diameter: 48dp           │
  │  stroke: 4dp               │   │  stroke: 4dp              │
  │  track: Secondary Container│   │  track: transparent       │
  │  indicator: 75% arc        │   │  indicator: spinner arc   │
  │  Color: Primary            │   │  Color: Primary           │
  └────────────────────────────┘   └───────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Linear Determinate large and connect numbered labels:
  1. Track — full width, 4dp high, secondaryContainer background
  2. Indicator — primary color, filled to match the progress
  3. Stop indicator (optional) — mark at the end point (determinate only)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property              | Linear             | Circular | Token                          |
  |-----------------------|--------------------|----------|--------------------------------|
  | Track height / stroke | 4 dp               | 4 dp     | —                              |
  | Circle diameter       | —                  | 48 dp    | —                              |
  | Indicator color       | primary            | primary  | colorScheme.primary            |
  | Track bg color        | secondaryContainer | —        | colorScheme.secondaryContainer |
  | Stroke cap            | rounded            | rounded  | StrokeCap.round                |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────────┐
  │  Circular (full-screen loading) │
  │  Linear (above the content)     │
  │  → CircularProgressIndicator    │
  └─────────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Same                       │
  │  → LinearProgressIndicator  │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Linear (top bar)           │
  │  Circular (one area)        │
  │  → LinearProgressIndicator  │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Progress Indicators Guide" frame and register each one as a reusable component
- Place 4 components side by side, gap 24px:

  ProgressIndicators/LinearDeterminate — shows progress:
  · Component name: "ProgressIndicators/LinearDeterminate"
  · Width: 360dp, height: 4dp
  · Track: Secondary Container
  · Indicator: Primary (example: 60% filled)
  · Cap at both ends: rounded

  ProgressIndicators/LinearIndeterminate — animation (drawn as a still):
  · Component name: "ProgressIndicators/LinearIndeterminate"
  · Width: 360dp, height: 4dp
  · Track: Secondary Container
  · Indicator: Primary (drawn wavy)

  ProgressIndicators/CircularDeterminate — circular progress:
  · Component name: "ProgressIndicators/CircularDeterminate"
  · Size: 48×48dp, stroke: 4dp
  · Track: Secondary Container
  · Indicator: Primary (75% arc)

  ProgressIndicators/CircularIndeterminate — circular loading:
  · Component name: "ProgressIndicators/CircularIndeterminate"
  · Size: 48×48dp, stroke: 4dp
  · Indicator: Primary (spinner)


  No states — shown in a single state only

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Linear determinate
  LinearProgressIndicator(value: 0.6)

  // Linear indeterminate
  LinearProgressIndicator()

  // Circular determinate
  CircularProgressIndicator(value: 0.75)

  // Circular indeterminate (spinner)
  CircularProgressIndicator()

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// Linear determinate — shows progress (default, colors come from the theme)
LinearProgressIndicator(
  value: 0.6,  // 0.0 ~ 1.0
  color: cs.primary,
  backgroundColor: cs.secondaryContainer,
  borderRadius: BorderRadius.circular(4), // M3 rounded cap
)

// Linear indeterminate — loading (duration unknown)
const LinearProgressIndicator()

// Circular indeterminate — spinner (default)
const CircularProgressIndicator()

// Circular determinate — circular progress
CircularProgressIndicator(
  value: 0.75,
  strokeWidth: 4,        // M3 default 4dp
  strokeCap: StrokeCap.round,
  color: cs.primary,
  backgroundColor: cs.secondaryContainer,
)

// Small Circular — in place of a button/icon (compact)
const SizedBox(
  width: 24,
  height: 24,
  child: CircularProgressIndicator(strokeWidth: 3),
)
```
