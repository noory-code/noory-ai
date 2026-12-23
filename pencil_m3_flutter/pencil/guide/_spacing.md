# Spacing

## M3 links

| Page | URL |
|--------|-----|
| Layout | https://m3.material.io/foundations/layout/understanding-layout/overview |
| Spacing | https://m3.material.io/foundations/layout/applying-layout/compact |

## Token definitions

| Token | Value | Use |
|------|-----|------|
| $spacing/0 | 0 dp | No spacing |
| $spacing/xs | 2 dp | Padding inside icons, minimum gap inside chips |
| $spacing/sm | 4 dp | Icon gap, inside chips |
| $spacing/md | 8 dp | Gap between list items, icon gap |
| $spacing/base | 12 dp | Default padding, padding inside cards |
| $spacing/lg | 16 dp | Content margin, gap within a section |
| $spacing/xl | 20 dp | Horizontal button padding |
| $spacing/2xl | 24 dp | Card padding, section gap |
| $spacing/3xl | 32 dp | Gap between sections |
| $spacing/4xl | 40 dp | Horizontal page padding, section header gap |

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to register the Design Token variables in Pencil and create the "Spacing Guide" frame.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/foundations/layout/understanding-layout/overview

---

## Register variables (Variables)

First, register the variables below as type number under the "Design Tokens" theme > Default in the Variables panel of material-design-guide.lib.pen. If they are already registered, check their values and correct any that differ from the table:

| Variable | Value |
|--------|-----|
| $spacing/0 | 0 |
| $spacing/xs | 2 |
| $spacing/sm | 4 |
| $spacing/md | 8 |
| $spacing/base | 12 |
| $spacing/lg | 16 |
| $spacing/xl | 20 |
| $spacing/2xl | 24 |
| $spacing/3xl | 32 |
| $spacing/4xl | 40 |

---

## Frame settings
- Name: "Spacing Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Spacing"  (32px, bold, On-Surface)
- Subtitle: "Design Token · Spacing Scale"  (14px, On-Surface-Variant)
- Link: "m3.material.io/foundations/layout"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · 0 (0dp) — no spacing
  · xs (2dp) — padding inside icons, minimum gap inside chips
  · sm (4dp) — icon gap, inside chips
  · md (8dp) — gap between list items, icon gap
  · base (12dp) — default padding, padding inside cards
  · lg (16dp) — content margin, gap within a section
  · xl (20dp) — horizontal button padding
  · 2xl (24dp) — card padding, section gap
  · 3xl (32dp) — gap between sections
  · 4xl (40dp) — horizontal page padding, section header gap

---

## Section 3 — Token Scale
- Subheading: "Token Scale"  (20px, 600)
- 10 tokens stacked vertically, each row:

  [token name label 120px] [bar (width=value×4px, height 24px, bg=Primary, opacity 0.8)] [value text]

  · $spacing/0    → 0dp   → no bar (show a dotted line)
  · $spacing/xs   → 2dp   → bar width 8px
  · $spacing/sm   → 4dp   → bar width 16px
  · $spacing/md   → 8dp   → bar width 32px
  · $spacing/base → 12dp  → bar width 48px
  · $spacing/lg   → 16dp  → bar width 64px
  · $spacing/xl   → 20dp  → bar width 80px
  · $spacing/2xl  → 24dp  → bar width 96px
  · $spacing/3xl  → 32dp  → bar width 128px
  · $spacing/4xl  → 40dp  → bar width 160px

---

## Section 4 — Usage Examples
- Subheading: "Usage Examples"  (20px, 600)
- 3 example cards side by side, gap 24px:

  ┌─ Button padding ─────────────┐
  │  [← 20dp →][Label][← 20dp →] │
  │  $spacing/xl = 20dp          │
  └──────────────────────────────┘

  ┌─ List item gap ──────┐
  │  icon [8dp gap] text │
  │  $spacing/md = 8dp   │
  └──────────────────────┘

  ┌─ Page margin ────────┐
  │  [← 40dp →] content  │
  │  $spacing/4xl = 40dp │
  └──────────────────────┘

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Token | Value | Main uses |
  |------|-----|----------|
  | $spacing/0 | 0 dp | No spacing |
  | $spacing/xs | 2 dp | Inside icons, chip minimum |
  | $spacing/sm | 4 dp | Icon gap, inside chips |
  | $spacing/md | 8 dp | Item gap, icon gap |
  | $spacing/base | 12 dp | Default padding |
  | $spacing/lg | 16 dp | Content margin |
  | $spacing/xl | 20 dp | Button padding |
  | $spacing/2xl | 24 dp | Card padding |
  | $spacing/3xl | 32 dp | Section gap |
  | $spacing/4xl | 40 dp | Page margin |

---

## Section 6 — Flutter Usage
- Subheading: "Flutter Usage"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // AppSpacing tokens (lib/src/tokens.dart)
  import 'package:<app>/src/design/<appname>_ui.dart';

  // EdgeInsets
  padding: EdgeInsets.all(AppSpacing.base)                               // 12dp
  padding: EdgeInsets.symmetric(horizontal: AppSpacing.xl, vertical: AppSpacing.base) // 20, 12dp

  // SizedBox gaps
  SizedBox(height: AppSpacing.md)    // 8dp — gap between list items
  SizedBox(height: AppSpacing.lg)    // 16dp — content margin
  SizedBox(height: AppSpacing.x4l)   // 40dp — page margin

  // Gap (flutter_gap package)
  Gap(AppSpacing.sm)    // 4dp
  Gap(AppSpacing.base)  // 12dp
  Gap(AppSpacing.x2l)   // 24dp

  // Together with colors
  Container(
    padding: EdgeInsets.all(AppSpacing.base),
    color: Theme.of(context).colorScheme.surfaceContainerHighest,
  )
