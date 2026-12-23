# Opacity

## M3 links

| Page | URL |
|--------|-----|
| Interaction States | https://m3.material.io/foundations/interaction/states/overview |
| State Layers | https://m3.material.io/foundations/interaction/states/state-layers |

## Token definitions (M3 State Layer Opacity)

| Token | Value | M3 State | Description |
|------|-----|---------|------|
| $opacity/disabled | 0.38 | Disabled | Disabled state (applied to the content) |
| $opacity/hover | 0.08 | Hovered | State Layer while the pointer is over the component |
| $opacity/focus | 0.12 | Focused | State Layer while focused |
| $opacity/pressed | 0.12 | Pressed | State Layer while touched or clicked |
| $opacity/dragged | 0.16 | Dragged | State Layer while dragged |

> State Layer: a color (On-Surface or Primary) laid over a component at a set opacity to show its state.

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to register the Design Token variables in Pencil and create the "Opacity Guide" frame.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/foundations/interaction/states/overview

---

## Register variables (Variables)

First, register the variables below as type number under the "Design Tokens" theme > Default in the Variables panel of material-design-guide.lib.pen:

| Variable | Value |
|--------|-----|
| $opacity/disabled | 0.38 |
| $opacity/hover | 0.08 |
| $opacity/focus | 0.12 |
| $opacity/pressed | 0.12 |
| $opacity/dragged | 0.16 |

---

## Frame settings
- Name: "Opacity Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Opacity"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · State Layer Opacity"  (14px, On-Surface-Variant)
- Link: "m3.material.io/foundations/interaction/states/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · disabled (0.38) — opacity of the content (text, icons) of a disabled component
  · hover (0.08) — State Layer color while the pointer is over the component
  · focus (0.12) — State Layer color on keyboard/accessibility focus
  · pressed (0.12) — State Layer color on touch or click
  · dragged (0.16) — State Layer color during a drag

---

## Section 3 — State Layer visualization
- Subheading: "State Layer Visualization"  (20px, 600)
- Description: "State Layer = On-Surface (or Primary) laid over the component at a set opacity"  (14px, On-Surface-Variant)
- 5 cards in a horizontal row, gap 16px, card size 120×80dp:

  Each card:
  - Background (bottom): Surface Container (the full 80dp)
  - State Layer (top): On-Surface at the state's opacity
  - Center text: state name  (14px, bold, On-Surface)
  - Bottom text: opacity value  (12px, Primary)

  · Disabled — opacity 0.38
  · Hover — opacity 0.08
  · Focus — opacity 0.12
  · Pressed — opacity 0.12
  · Dragged — opacity 0.16

---

## Section 4 — Special rule for the Disabled state
- Subheading: "Disabled State"  (20px, 600)
- Description box (background: Error Container, radius 12dp, padding 16dp):
  "Disabled is not a State Layer.
  Container: On-Surface × 0.12 (background)
  Content (text, icons): On-Surface × 0.38 ($opacity/disabled)
  → The M3 spec requires both layers, always."

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Token | Value | State | State Layer color |
  |------|-----|-------|----------------|
  | $opacity/disabled | 0.38 | Disabled | — (applied directly to the content) |
  | $opacity/hover | 0.08 | Hovered | On-Surface or Primary |
  | $opacity/focus | 0.12 | Focused | On-Surface or Primary |
  | $opacity/pressed | 0.12 | Pressed | On-Surface or Primary |
  | $opacity/dragged | 0.16 | Dragged | On-Surface or Primary |

---

## Section 6 — Flutter Usage
- Subheading: "Flutter Usage"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // AppOpacity tokens (lib/src/tokens.dart)
  import 'package:<app>/src/design/<appname>_ui.dart';

  // Disabled content
  Opacity(
    opacity: AppOpacity.disabled, // 0.38
    child: Text('Disabled Label'),
  )

  // State Layer (the M3 way)
  final cs = Theme.of(context).colorScheme;
  ButtonStyle(
    overlayColor: WidgetStateProperty.resolveWith((states) {
      if (states.contains(WidgetState.hovered))
        return cs.onSurface.withValues(alpha: AppOpacity.hover);    // 0.08
      if (states.contains(WidgetState.focused))
        return cs.onSurface.withValues(alpha: AppOpacity.focus);    // 0.12
      if (states.contains(WidgetState.pressed))
        return cs.onSurface.withValues(alpha: AppOpacity.pressed);  // 0.12
      return null;
    }),
  )

  // InkWell custom splash
  InkWell(
    splashColor: cs.primary.withValues(alpha: AppOpacity.pressed),  // 0.12
    hoverColor:  cs.primary.withValues(alpha: AppOpacity.hover),    // 0.08
    focusColor:  cs.primary.withValues(alpha: AppOpacity.focus),    // 0.12
    child: ...,
  )
