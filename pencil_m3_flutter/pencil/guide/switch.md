# Switch

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/switch/overview |
| Guidelines | https://m3.material.io/components/switch/guidelines |
| Specs | https://m3.material.io/components/switch/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Switch | `Switch` |
| Adaptive | `Switch.adaptive()` |
| With label | `SwitchListTile` |

## When to use it

- For on/off settings that take effect immediately, such as turning a feature on
- When the state must change at once, without a confirm button
- To control several independent options with On/Off on a settings screen
- When on/off reads more clearly than a Checkbox

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full-width SwitchListTile, switch on the trailing (right) side |
| Tablet (medium) | Same; a 2-column settings layout is possible |
| Desktop/Web (expanded) | Inline label + Switch, with hover states |

## Variants

- **Standard** — default Switch
- **With icon** — shows an icon inside the thumb
- **Adaptive** — native style of the platform

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---


Follow the instructions below to create the "Switch Guide" frame in Pencil.

Draw everything inside this single "Switch Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)
Reference: https://m3.material.io/components/switch/overview

---

## Frame settings
- Name: "Switch Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Switch"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · switch"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/switch/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · For on/off settings that take effect immediately, such as turning a feature on
  · When the state must change at once, without a confirm button
  · To control several independent options with On/Off on a settings screen

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place the Off/On pair side by side, gap 24px

  ┌─ Off ───────────────────────────┐
  │  track: 52×32dp, corner 16dp    │
  │  track: surfaceContainerHighest │
  │  border: 2dp, outline           │
  │  thumb: 16dp, outline           │
  │  thumb position: left           │
  └─────────────────────────────────┘

  ┌─ On ─────────────────────────┐
  │  track: 52×32dp, corner 16dp │
  │  track: primary              │
  │  thumb: 24dp, onPrimary      │
  │  thumb position: right       │
  └──────────────────────────────┘

  ┌─ With Icon (On) ────────────┐
  │  Same structure             │
  │  thumb contents: check 16dp │
  │  Icon: onPrimaryContainer   │
  └─────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Switch in the On state large and connect numbered labels:
  1. Track — 52×32dp, corner 16dp (on: primary / off: surfaceContainerHighest)
  2. Thumb — 24dp (on: onPrimary) / 16dp (off: outline)
  3. Icon (optional) — 16dp, centered in the thumb (thumbIcon parameter)
  4. Touch target — 48dp high

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property             | Value (Off)             | Value (On) | Token                                          |
  |----------------------|-------------------------|------------|------------------------------------------------|
  | Track size           | 52 × 32 dp              | 52 × 32 dp | —                                              |
  | Track corner         | 16 dp                   | 16 dp      | —                                              |
  | Track bg             | surfaceContainerHighest | primary    | colorScheme.surfaceContainerHighest / .primary |
  | Track border         | outline 2dp             | none       | colorScheme.outline                            |
  | Thumb size           | 16 dp                   | 24 dp      | —                                              |
  | Thumb color          | outline                 | onPrimary  | colorScheme.outline / .onPrimary               |
  | Touch target         | 48 dp                   | Same       | —                                              |
  | Icon size (optional) | 16 dp                   | 16 dp      | —                                              |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Full-width SwitchListTile  │
  │  → SwitchListTile           │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  2-column settings possible │
  │  → SwitchListTile           │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Inline label + Switch      │
  │  → Switch + label Row       │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Switch Guide" frame and register each one as a reusable component
- Place 4 components side by side, gap 24px:

  Switch/Off — off:
  · Component name: "Switch/Off"
  · Track: 52×32dp, corner 16dp, Surface Container Highest
  · Track border: Outline 2dp
  · Thumb: 16×16dp, Outline color, on the left
  · Touch target: 48dp high

  Switch/On — on:
  · Component name: "Switch/On"
  · Track: 52×32dp, corner 16dp, Primary
  · Thumb: 24×24dp, On-Primary color, on the right

  Switch/Off/WithIcon — off + icon:
  · Component name: "Switch/Off/WithIcon"
  · Off structure + 16dp icon inside the Thumb, Surface-Variant

  Switch/On/WithIcon — on + icon:
  · Component name: "Switch/On/WithIcon"
  · On structure + 16dp check icon inside the Thumb, On-Primary-Container


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  Switch(value: isOn, onChanged: (v) => setState(() => isOn = v))
  Switch.adaptive(value: isOn, onChanged: (v) => setState(() => isOn = v))
  SwitchListTile(
    title: Text('Notifications'),
    value: isOn,
    onChanged: (v) => setState(() => isOn = v),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// SwitchListTile — settings screen (default, colors come from the theme)
SwitchListTile(
  title: const Text('Notifications'),
  subtitle: const Text('Get notifications from the app.'),
  value: _isOn,
  onChanged: (bool val) => setState(() => _isOn = val),
)

// Switch on its own — inline
Row(
  mainAxisAlignment: MainAxisAlignment.spaceBetween,
  children: [
    const Text('Dark mode'),
    Switch(
      value: _isDark,
      onChanged: (bool val) => setState(() => _isDark = val),
    ),
  ],
)

// thumbIcon — thumb with an icon
Switch(
  value: _isOn,
  thumbIcon: WidgetStateProperty.resolveWith<Icon?>((states) {
    if (states.contains(WidgetState.selected)) {
      return const Icon(Icons.check);  // On: check
    }
    return const Icon(Icons.close);  // Off: X
  }),
  onChanged: (val) => setState(() => _isOn = val),
)

// Switch.adaptive — native style per platform (iOS: Cupertino)
Switch.adaptive(
  value: _isOn,
  onChanged: (val) => setState(() => _isOn = val),
)

// Disabled — onChanged: null
Switch(value: false, onChanged: null)
SwitchListTile(title: const Text('Disabled'), value: false, onChanged: null)
```
