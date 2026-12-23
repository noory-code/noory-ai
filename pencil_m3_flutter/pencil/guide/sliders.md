# Sliders

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/sliders/overview |
| Guidelines | https://m3.material.io/components/sliders/guidelines |
| Specs | https://m3.material.io/components/sliders/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Continuous slider | `Slider` |
| Discrete slider | `Slider` (divisions parameter) |
| Range slider | `RangeSlider` |
| Centered slider | `Slider` (custom implementation) |

## When to use it

- To pick one value from a continuous range, such as volume or brightness
- To set a minimum and maximum together, such as a price or date range
- When you need stepped, discrete values
- When dragging is more intuitive than typing an exact number

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full-width Slider, large enough touch target (48dp high) |
| Tablet (medium) | Fixed width, max 600dp |
| Desktop/Web (expanded) | Mouse dragging and arrow-key control are required |

## Variants

- **Continuous** — picks a value smoothly
- **Discrete** — moves in fixed steps
- **Range** — picks a start and an end value
- **Centered** — adjusts both ways from the middle

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Sliders Guide" frame in Pencil.

Draw everything inside this single "Sliders Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)
Reference: https://m3.material.io/components/sliders/overview

---

## Frame settings
- Name: "Sliders Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Sliders"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · sliders"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/sliders/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To pick one value from a continuous range, such as volume or brightness
  · To set a minimum and maximum together, such as a price range
  · When dragging is more intuitive than typing an exact number

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Stack 4 variants vertically (each width 320dp), gap 24px

  ┌─ Continuous (width 320dp) ───────────────────────┐
  │  track height: 4dp                               │
  │  active track: Primary (left 60%)                │
  │  inactive track: Secondary Container (right)     │
  │  thumb: 20dp circle, Primary, shadow dp1         │
  └──────────────────────────────────────────────────┘

  ┌─ Discrete (width 320dp) ─────────────────────────┐
  │  Same structure + tick marks                     │
  │  tick marks: 5 dots (4×4dp, On-Surface)          │
  │  thumb: 20dp, Primary                            │
  └──────────────────────────────────────────────────┘

  ┌─ Range (width 320dp) ────────────────────────────┐
  │  2 thumbs (20dp, Primary)                        │
  │  Between the thumbs: active track (Primary)      │
  │  Outside: inactive track (Secondary Container)   │
  └──────────────────────────────────────────────────┘

  ┌─ Centered (width 320dp) ─────────────────────────┐
  │  active track grows both ways from the center    │
  │  Center reference: 1dp vertical line             │
  └──────────────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Continuous Slider large and connect numbered labels:
  1. Track (active) — primary, 4dp high
  2. Track (inactive) — secondaryContainer, 4dp high
  3. Thumb — 20dp circle, primary
  4. Value label (optional) — bubble text above the thumb (labelMedium)
  5. Tick marks (discrete) — 4dp dots, onSurface

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property             | Value              | Token                          |
  |----------------------|--------------------|--------------------------------|
  | Track height         | 4 dp               | —                              |
  | Thumb size           | 20 dp              | —                              |
  | Touch target         | 48 dp height       | —                              |
  | Tick mark size       | 4 dp               | —                              |
  | Active track color   | primary            | colorScheme.primary            |
  | Inactive track color | secondaryContainer | colorScheme.secondaryContainer |
  | Thumb color          | primary            | colorScheme.primary            |
  | Tick mark color      | onSurface          | colorScheme.onSurface          |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ─────────────┐
  │  Full width, 48dp touch target │
  │  → Slider                      │
  └────────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Fixed width, max 600dp     │
  │  → Slider                   │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Mouse and keyboard control │
  │  → Slider                   │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Sliders Guide" frame and register each one as a reusable component
- Place 3 components side by side, gap 24px:

  Sliders/Continuous — continuous values:
  · Component name: "Sliders/Continuous"
  · Width: 320dp, touch target height: 48dp
  · Active track: 4dp, Primary (left 60%)
  · Inactive track: 4dp, Secondary Container
  · Thumb: 20dp circle, Primary, Shadow Level 1

  Sliders/Discrete — stepped values:
  · Component name: "Sliders/Discrete"
  · Same structure, with tick marks
  · Tick marks: 4dp dots, On-Surface

  Sliders/Range — range selection:
  · Component name: "Sliders/Range"
  · 2 Thumbs (20dp, Primary)
  · Between the two Thumbs: Active track (Primary)
  · Outside: Inactive track (Secondary Container)


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  // Continuous
  Slider(value: _value, onChanged: (v) => setState(() => _value = v))

  // Discrete
  Slider(value: _value, divisions: 5, label: '${_value.round()}',
         onChanged: (v) => setState(() => _value = v))

  // Range
  RangeSlider(
    values: _rangeValues,
    onChanged: (v) => setState(() => _rangeValues = v),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

// Continuous Slider — basic (colors come from the theme)
Slider(
  value: _value,
  min: 0,
  max: 100,
  onChanged: (v) => setState(() => _value = v),
)

// Discrete Slider — fixed steps (shows a label)
Slider(
  value: _value,
  min: 0,
  max: 100,
  divisions: 5,
  label: '${_value.round()}',
  onChanged: (v) => setState(() => _value = v),
)

// Range Slider — picks a minimum and maximum together
RangeSlider(
  values: _rangeValues,
  min: 0,
  max: 100,
  divisions: 10,
  labels: RangeLabels(
    '${_rangeValues.start.round()}',
    '${_rangeValues.end.round()}',
  ),
  onChanged: (v) => setState(() => _rangeValues = v),
)

// onChangeStart / onChangeEnd — callbacks when a drag starts and ends
Slider(
  value: _value,
  onChangeStart: (v) => print('Drag started: $v'),
  onChangeEnd: (v) => print('Drag ended: $v'),
  onChanged: (v) => setState(() => _value = v),
)

// Disabled — onChanged: null
Slider(value: 0.5, onChanged: null)
```
