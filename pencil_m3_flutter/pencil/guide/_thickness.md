# Thickness

## M3 links

| Page | URL |
|--------|-----|
| Divider | https://m3.material.io/components/divider/overview |
| Text Field | https://m3.material.io/components/text-fields/overview |

## Token definitions

| Token | Value | Use |
|------|-----|------|
| $thickness/thin | 0.5 dp | Secondary Divider, hairline separators |
| $thickness/md | 1 dp | Default Divider, OutlinedButton, TextField outline |
| $thickness/thick | 2 dp | Focused TextField, Focused OutlinedButton, emphasized border |

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to register the Design Token variables in Pencil and create the "Thickness Guide" frame.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/divider/overview

---

## Register variables (Variables)

First, register the variables below as type number under the "Design Tokens" theme > Default in the Variables panel of material-design-guide.lib.pen. If they are already registered, use them as they are:

| Variable | Value |
|--------|-----|
| $thickness/thin | 0.5 |
| $thickness/md | 1 |
| $thickness/thick | 2 |

---

## Frame settings
- Name: "Thickness Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Thickness"  (32px, bold, On-Surface)
- Subtitle: "Line thickness tokens — Divider · Border · Outline"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/divider/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · thin (0.5dp) — secondary dividers, subtle separation of areas
  · md (1dp) — default Divider, OutlinedButton, default TextField outline
  · thick (2dp) — Focused TextField, Focused OutlinedButton, emphasized border

---

## Section 3 — Thickness Scale
- Subheading: "Thickness Scale"  (20px, 600)
- 3 rows stacked vertically, each row:

  [token name label 140px] [horizontal line (length 200px, height=value dp, bg=On-Surface)] [value text (Primary)]

  · $thickness/thin  → 0.5dp → line height 0.5px (draw it dotted)
  · $thickness/md    → 1dp   → line height 1px
  · $thickness/thick → 2dp   → line height 2px

---

## Section 4 — Context Examples
- Subheading: "Context Examples"  (20px, 600)
- 3 example cards side by side, gap 24px:

  ┌─ Divider ───────────────────────┐
  │  Text                           │
  │  ────────────────── (1dp)       │
  │  Text                           │
  │  $thickness/md = 1dp            │
  └─────────────────────────────────┘

  ┌─ OutlinedButton ───────────────┐
  │  ┌─────────────────────┐       │
  │  │      Label          │ 1dp   │
  │  └─────────────────────┘       │
  │  $thickness/md = 1dp            │
  └─────────────────────────────────┘

  ┌─ Focused TextField ────────────┐
  │  ══════════════════════ (2dp)  │
  │  Label                         │
  │  $thickness/thick = 2dp        │
  └─────────────────────────────────┘

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Token | Value | Main uses |
  |------|-----|----------|
  | $thickness/thin | 0.5 dp | Secondary divider |
  | $thickness/md | 1 dp | Divider, OutlinedButton, TextField |
  | $thickness/thick | 2 dp | Focused state |

---

## Section 6 — Flutter Usage
- Subheading: "Flutter Usage"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // AppThickness tokens (lib/src/tokens.dart)
  import 'package:<app>/src/design/<appname>_ui.dart';

  // Divider
  Divider(thickness: AppThickness.md)         // 1dp
  Divider(thickness: AppThickness.thin)        // 0.5dp

  // OutlinedButton border
  OutlinedButton(
    style: OutlinedButton.styleFrom(
      side: BorderSide(width: AppThickness.md), // 1dp
    ),
    onPressed: () {},
    child: Text('Label'),
  )

  // TextField focused border
  TextField(
    decoration: InputDecoration(
      enabledBorder: OutlineInputBorder(
        borderSide: BorderSide(width: AppThickness.md),    // 1dp
      ),
      focusedBorder: OutlineInputBorder(
        borderSide: BorderSide(width: AppThickness.thick), // 2dp
      ),
    ),
  )

  // Container border
  Container(
    decoration: BoxDecoration(
      border: Border.all(width: AppThickness.md),
      borderRadius: BorderRadius.circular(AppRadius.sm),
    ),
  )
