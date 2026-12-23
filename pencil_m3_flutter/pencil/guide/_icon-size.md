# Icon Size

## M3 links

| Page | URL |
|--------|-----|
| Icons | https://m3.material.io/styles/icons/overview |
| Icon Button | https://m3.material.io/components/icon-buttons/overview |

## Token definitions

| Token | Value | Main uses |
|------|-----|---------|
| $icon/sm | 18 dp | Leading/trailing icons in buttons, icons next to inline text |
| $icon/base | 20 dp | Small IconButton, Chip icons |
| $icon/md | 24 dp | Default icon size (NavigationBar, AppBar, ListTile) |
| $icon/lg | 36 dp | Emphasized icons, secondary icons on empty states |
| $icon/xl | 48 dp | Main icon on empty states, in place of an onboarding illustration |

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to register the Design Token variables in Pencil and create the "Icon Size Guide" frame.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/styles/icons/overview

---

## Register variables (Variables)

First, register the variables below as type number under the "Design Tokens" theme > Default in the Variables panel of material-design-guide.lib.pen:

| Variable | Value |
|--------|-----|
| $icon/sm | 18 |
| $icon/base | 20 |
| $icon/md | 24 |
| $icon/lg | 36 |
| $icon/xl | 48 |

---

## Frame settings
- Name: "Icon Size Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Icon Size"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · Icon size tokens"  (14px, On-Surface-Variant)
- Link: "m3.material.io/styles/icons/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · sm (18dp) — leading/trailing icons in buttons, icons next to inline text
  · base (20dp) — small IconButton, icons in a Chip
  · md (24dp) — default. NavigationBar, AppBar and ListTile icons
  · lg (36dp) — emphasized icons, secondary icons on empty states
  · xl (48dp) — main icon on empty states, onboarding screens

---

## Section 3 — Size Scale
- Subheading: "Size Scale"  (20px, 600)
- 5 icons in a horizontal row, bottom-aligned, gap 32px:

  Each icon:
  - Icon: favorite (Material Symbol) or an equivalent symbol
  - Color: On-Surface
  - Icon size: the token value (18/20/24/36/48dp)
  - Token name label below the icon: 12px, On-Surface-Variant
  - Value below the token name: 12px, Primary

  Left to right: $icon/sm (18dp) · $icon/base (20dp) · $icon/md (24dp) · $icon/lg (36dp) · $icon/xl (48dp)

---

## Section 4 — Context Examples
- Subheading: "Context Examples"  (20px, 600)
- 3 examples side by side, gap 24px:

  ┌─ AppBar icon ───────────────┐
  │  [← icon 24dp] AppBar Title │
  │  $icon/md = 24dp            │
  └─────────────────────────────┘

  ┌─ Leading icon in a button ──┐
  │  [icon 18dp] Label          │
  │  $icon/sm = 18dp            │
  └─────────────────────────────┘

  ┌─ Empty state ─────────────┐
  │       [icon 48dp]         │
  │  "No results"             │
  │  $icon/xl = 48dp          │
  └───────────────────────────┘

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Token | Size | Touch area | Main uses |
  |------|------|---------|---------|
  | $icon/sm | 18 dp | — | Button leading icon, inline |
  | $icon/base | 20 dp | — | Small IconButton, Chip |
  | $icon/md | 24 dp | 48×48 dp | Default (AppBar, Nav, List) |
  | $icon/lg | 36 dp | — | Emphasized icons |
  | $icon/xl | 48 dp | — | Empty State, onboarding |

---

## Section 6 — Flutter Usage
- Subheading: "Flutter Usage"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // AppIconSize tokens (lib/src/tokens.dart)
  import 'package:<app>/src/design/<appname>_ui.dart';

  // Icon sizes
  Icon(Icons.favorite, size: AppIconSize.sm)    // 18dp
  Icon(Icons.favorite, size: AppIconSize.base)  // 20dp
  Icon(Icons.favorite, size: AppIconSize.md)    // 24dp (default)
  Icon(Icons.favorite, size: AppIconSize.lg)    // 36dp
  Icon(Icons.favorite, size: AppIconSize.xl)    // 48dp

  // Button with leading icon
  FilledButton.icon(
    onPressed: () {},
    icon: Icon(Icons.add, size: AppIconSize.sm), // 18dp
    label: Text('Label'),
  )

  // Empty state with colorScheme
  Icon(
    Icons.inbox_outlined,
    size: AppIconSize.xl,  // 48dp
    color: Theme.of(context).colorScheme.onSurfaceVariant,
  )
