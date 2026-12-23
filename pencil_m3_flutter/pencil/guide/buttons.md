# Buttons

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/buttons/overview |
| Guidelines | https://m3.material.io/components/buttons/guidelines |
| Specs | https://m3.material.io/components/buttons/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Elevated | `ElevatedButton` |
| Elevated + Icon | `ElevatedButton.icon()` |
| Filled | `FilledButton` |
| Filled + Icon | `FilledButton.icon()` |
| Filled Tonal | `FilledButton.tonal()` |
| Filled Tonal + Icon | `FilledButton.tonalIcon()` |
| Outlined | `OutlinedButton` |
| Outlined + Icon | `OutlinedButton.icon()` |
| Text | `TextButton` |
| Text + Icon | `TextButton.icon()` |

## When to use it

- **Filled** — the most important action on the screen (Save, Done, etc.)
- **Filled Tonal** — a secondary action, one step below the main one
- **Elevated** — to make a button stand out in a flat layout
- **Outlined** — medium emphasis; set apart by an outline, no background
- **Text** — lowest emphasis; secondary actions and inline links

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full-width or fixed-size button |
| Tablet (medium) | Fixed size, fitted to the content width |
| Desktop/Web (expanded) | Fixed size, left-aligned or at the bottom of the form |

> Use the same widget on every screen size. Only the layout (width, position) changes.

## Variants

- Type: Elevated / Filled / FilledTonal / Outlined / Text
- Shape: Rounded (AppRadius.full = 9999dp) / Rect (AppRadius.sm = 12dp)
- Size: Small (AppButtonSize.sm = 32dp) / Medium (AppButtonSize.md = 40dp) / Large (AppButtonSize.lg = 48dp)
- Icon: Label only / Icon+Label

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Buttons Guide" frame in Pencil.
Draw everything inside this single "Buttons Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/buttons/overview

---

## Frame settings
- Name: "Buttons Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Buttons"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · buttons"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/buttons/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · Filled — the most important action (Save, Done)
  · Filled Tonal — a secondary action, one step below the main one
  · Elevated — when a flat layout needs visual separation
  · Outlined — medium emphasis, set apart by a border
  · Text — lowest emphasis, secondary actions

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place each of the 5 types in its own row (group), gap 32px between types
- In each type row, lay out 6 Label only (Rounded×3 + Rect×3) / 6 Icon+Label horizontally, gap 12px

  ─── Elevated ──────────────────────────────────────────────────────────────
  Label only (left to right):
  ┌──Rounded/sm──┐  ┌──Rounded/md──┐  ┌──Rounded/lg──┐  ┌──Rect/sm──┐  ┌──Rect/md──┐  ┌──Rect/lg──┐
  │h:32dp full   │  │h:40dp full   │  │h:48dp full   │  │h:32dp 12dp│  │h:40dp 12dp│  │h:48dp 12dp│
  │bg:SurfContLow│  │bg:SurfContLow│  │bg:SurfContLow│  │bg:SurfCont│  │bg:SurfCont│  │bg:SurfCont│
  │label:Primary │  │label:Primary │  │label:Primary │  │label:Prim │  │label:Prim │  │label:Prim │
  │pad:16dp,12sp │  │pad:24dp,14sp │  │pad:32dp,16sp │  │pad:16dp   │  │pad:24dp   │  │pad:32dp   │
  │Elevation L1  │  │Elevation L1  │  │Elevation L1  │  │Elev L1    │  │Elev L1    │  │Elev L1    │
  └──────────────┘  └──────────────┘  └──────────────┘  └───────────┘  └───────────┘  └───────────┘
  Icon+Label (the 6 above, each with an 18/18/20dp leading icon, gap 8dp):
  Rounded/sm/Icon  Rounded/md/Icon  Rounded/lg/Icon  Rect/sm/Icon  Rect/md/Icon  Rect/lg/Icon

  ─── Filled ────────────────────────────────────────────────────────────────
  Label only:
  ┌──Rounded/sm──┐  ┌──Rounded/md──┐  ┌──Rounded/lg──┐  ┌──Rect/sm──┐  ┌──Rect/md──┐  ┌──Rect/lg──┐
  │h:32dp full   │  │h:40dp full   │  │h:48dp full   │  │h:32dp 12dp│  │h:40dp 12dp│  │h:48dp 12dp│
  │bg:Primary    │  │bg:Primary    │  │bg:Primary    │  │bg:Primary │  │bg:Primary │  │bg:Primary │
  │label:OnPrim  │  │label:OnPrim  │  │label:OnPrim  │  │label:OnPrim│  │label:OnPrim│  │label:OnPrim│
  │pad:16dp,12sp │  │pad:24dp,14sp │  │pad:32dp,16sp │  │pad:16dp   │  │pad:24dp   │  │pad:32dp   │
  └──────────────┘  └──────────────┘  └──────────────┘  └───────────┘  └───────────┘  └───────────┘
  Icon+Label: Rounded/sm/Icon  Rounded/md/Icon  Rounded/lg/Icon  Rect/sm/Icon  Rect/md/Icon  Rect/lg/Icon

  ─── FilledTonal ────────────────────────────────────────────────────────────
  Label only:
  ┌──Rounded/sm──┐  ┌──Rounded/md──┐  ┌──Rounded/lg──┐  ┌──Rect/sm──┐  ┌──Rect/md──┐  ┌──Rect/lg──┐
  │h:32dp full   │  │h:40dp full   │  │h:48dp full   │  │h:32dp 12dp│  │h:40dp 12dp│  │h:48dp 12dp│
  │bg:SecCont    │  │bg:SecCont    │  │bg:SecCont    │  │bg:SecCont │  │bg:SecCont │  │bg:SecCont │
  │label:OnSecCo │  │label:OnSecCo │  │label:OnSecCo │  │lbl:OnSecCo│  │lbl:OnSecCo│  │lbl:OnSecCo│
  │pad:16dp,12sp │  │pad:24dp,14sp │  │pad:32dp,16sp │  │pad:16dp   │  │pad:24dp   │  │pad:32dp   │
  └──────────────┘  └──────────────┘  └──────────────┘  └───────────┘  └───────────┘  └───────────┘
  Icon+Label: Rounded/sm/Icon  Rounded/md/Icon  Rounded/lg/Icon  Rect/sm/Icon  Rect/md/Icon  Rect/lg/Icon

  ─── Outlined ────────────────────────────────────────────────────────────────
  Label only:
  ┌──Rounded/sm──┐  ┌──Rounded/md──┐  ┌──Rounded/lg──┐  ┌──Rect/sm──┐  ┌──Rect/md──┐  ┌──Rect/lg──┐
  │h:32dp full   │  │h:40dp full   │  │h:48dp full   │  │h:32dp 12dp│  │h:40dp 12dp│  │h:48dp 12dp│
  │bg:transparent│  │bg:transparent│  │bg:transparent│  │bg:transp. │  │bg:transp. │  │bg:transp. │
  │border:Outl 1dp│  │border:Outl 1dp│  │border:Outl 1dp│  │border:Outl│  │border:Outl│  │border:Outl│
  │label:Primary │  │label:Primary │  │label:Primary │  │label:Prim │  │label:Prim │  │label:Prim │
  │pad:16dp,12sp │  │pad:24dp,14sp │  │pad:32dp,16sp │  │pad:16dp   │  │pad:24dp   │  │pad:32dp   │
  └──────────────┘  └──────────────┘  └──────────────┘  └───────────┘  └───────────┘  └───────────┘
  Icon+Label: Rounded/sm/Icon  Rounded/md/Icon  Rounded/lg/Icon  Rect/sm/Icon  Rect/md/Icon  Rect/lg/Icon

  ─── Text ────────────────────────────────────────────────────────────────────
  Label only:
  ┌──Rounded/sm──┐  ┌──Rounded/md──┐  ┌──Rounded/lg──┐  ┌──Rect/sm──┐  ┌──Rect/md──┐  ┌──Rect/lg──┐
  │h:32dp full   │  │h:40dp full   │  │h:48dp full   │  │h:32dp 12dp│  │h:40dp 12dp│  │h:48dp 12dp│
  │bg:transparent│  │bg:transparent│  │bg:transparent│  │bg:transp. │  │bg:transp. │  │bg:transp. │
  │label:Primary │  │label:Primary │  │label:Primary │  │label:Prim │  │label:Prim │  │label:Prim │
  │pad:16dp,12sp │  │pad:24dp,14sp │  │pad:32dp,16sp │  │pad:16dp   │  │pad:24dp   │  │pad:32dp   │
  └──────────────┘  └──────────────┘  └──────────────┘  └───────────┘  └───────────┘  └───────────┘
  Icon+Label: Rounded/sm/Icon  Rounded/md/Icon  Rounded/lg/Icon  Rect/sm/Icon  Rect/md/Icon  Rect/lg/Icon

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Filled Button large and connect numbered labels:
  1. Container — height 40dp, corner 20dp, Primary background
  2. Label text — 14sp, On-Primary, center
  3. Leading icon (optional) — 18dp, On-Primary, left
  4. Trailing icon (optional) — 18dp, On-Primary, right

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property         | Small         | Medium        | Large         |
  |------------------|---------------|---------------|---------------|
  | Height           | 32 dp         | 40 dp         | 48 dp         |
  | AppButtonSize    | .sm           | .md           | .lg           |
  | Corner (Rounded) | full (9999dp) | full (9999dp) | full (9999dp) |
  | Corner (Rect)    | sm (12dp)     | sm (12dp)     | sm (12dp)     |
  | Horizontal pad   | 16 dp         | 24 dp         | 32 dp         |
  | Icon size        | 18 dp         | 18 dp         | 20 dp         |
  | Icon gap         | 8 dp          | 8 dp          | 8 dp          |
  | Label font       | 12sp, medium  | 14sp, medium  | 16sp, medium  |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Full width or fixed size   │
  │  → FilledButton             │
  └─────────────────────────────┘

  ┌─ Tablet / medium ─────────────┐
  │  Fixed, fitted to the content │
  │  → FilledButton               │
  └───────────────────────────────┘

  ┌─ Desktop / expanded ─────────────┐
  │  Fixed size, left or form bottom │
  │  → FilledButton                  │
  └──────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the 60 components below inside this "Buttons Guide" frame and register each one as a reusable component
- Arrangement: one group per type (5 types), horizontal within a group, gap 12px, gap 32px between groups

  ─── Elevated (12) ──────────────────────────────────────────────────────────

  Buttons/Elevated/Rounded/sm:
  · Height 32dp, corner full (9999dp), horizontal padding 16dp
  · bg: Surface Container Low, label: Primary (12sp medium)
  · Elevation Level 1 (shadow)
  · Component name: "Buttons/Elevated/Rounded/sm"

  Buttons/Elevated/Rounded/md:
  · Height 40dp, corner full (9999dp), horizontal padding 24dp
  · bg: Surface Container Low, label: Primary (14sp medium)
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rounded/md"

  Buttons/Elevated/Rounded/lg:
  · Height 48dp, corner full (9999dp), horizontal padding 32dp
  · bg: Surface Container Low, label: Primary (16sp medium)
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rounded/lg"

  Buttons/Elevated/Rect/sm:
  · Height 32dp, corner 12dp, horizontal padding 16dp
  · bg: Surface Container Low, label: Primary (12sp medium)
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rect/sm"

  Buttons/Elevated/Rect/md:
  · Height 40dp, corner 12dp, horizontal padding 24dp
  · bg: Surface Container Low, label: Primary (14sp medium)
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rect/md"

  Buttons/Elevated/Rect/lg:
  · Height 48dp, corner 12dp, horizontal padding 32dp
  · bg: Surface Container Low, label: Primary (16sp medium)
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rect/lg"

  Buttons/Elevated/Rounded/sm/Icon:
  · Height 32dp, corner full, horizontal padding 16dp
  · bg: Surface Container Low, label: Primary (12sp medium)
  · Leading icon 18dp, color: Primary, icon-label gap 8dp
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rounded/sm/Icon"

  Buttons/Elevated/Rounded/md/Icon:
  · Height 40dp, corner full, horizontal padding 24dp
  · bg: Surface Container Low, label: Primary (14sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rounded/md/Icon"

  Buttons/Elevated/Rounded/lg/Icon:
  · Height 48dp, corner full, horizontal padding 32dp
  · bg: Surface Container Low, label: Primary (16sp medium)
  · Leading icon 20dp, color: Primary, gap 8dp
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rounded/lg/Icon"

  Buttons/Elevated/Rect/sm/Icon:
  · Height 32dp, corner 12dp, horizontal padding 16dp
  · bg: Surface Container Low, label: Primary (12sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rect/sm/Icon"

  Buttons/Elevated/Rect/md/Icon:
  · Height 40dp, corner 12dp, horizontal padding 24dp
  · bg: Surface Container Low, label: Primary (14sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rect/md/Icon"

  Buttons/Elevated/Rect/lg/Icon:
  · Height 48dp, corner 12dp, horizontal padding 32dp
  · bg: Surface Container Low, label: Primary (16sp medium)
  · Leading icon 20dp, color: Primary, gap 8dp
  · Elevation Level 1
  · Component name: "Buttons/Elevated/Rect/lg/Icon"

  ─── Filled (12) ────────────────────────────────────────────────────────────

  Buttons/Filled/Rounded/sm:
  · Height 32dp, corner full (9999dp), horizontal padding 16dp
  · bg: Primary, label: On-Primary (12sp medium)
  · Component name: "Buttons/Filled/Rounded/sm"

  Buttons/Filled/Rounded/md:
  · Height 40dp, corner full (9999dp), horizontal padding 24dp
  · bg: Primary, label: On-Primary (14sp medium)
  · Component name: "Buttons/Filled/Rounded/md"

  Buttons/Filled/Rounded/lg:
  · Height 48dp, corner full (9999dp), horizontal padding 32dp
  · bg: Primary, label: On-Primary (16sp medium)
  · Component name: "Buttons/Filled/Rounded/lg"

  Buttons/Filled/Rect/sm:
  · Height 32dp, corner 12dp, horizontal padding 16dp
  · bg: Primary, label: On-Primary (12sp medium)
  · Component name: "Buttons/Filled/Rect/sm"

  Buttons/Filled/Rect/md:
  · Height 40dp, corner 12dp, horizontal padding 24dp
  · bg: Primary, label: On-Primary (14sp medium)
  · Component name: "Buttons/Filled/Rect/md"

  Buttons/Filled/Rect/lg:
  · Height 48dp, corner 12dp, horizontal padding 32dp
  · bg: Primary, label: On-Primary (16sp medium)
  · Component name: "Buttons/Filled/Rect/lg"

  Buttons/Filled/Rounded/sm/Icon:
  · Height 32dp, corner full, horizontal padding 16dp
  · bg: Primary, label: On-Primary (12sp medium)
  · Leading icon 18dp, color: On-Primary, gap 8dp
  · Component name: "Buttons/Filled/Rounded/sm/Icon"

  Buttons/Filled/Rounded/md/Icon:
  · Height 40dp, corner full, horizontal padding 24dp
  · bg: Primary, label: On-Primary (14sp medium)
  · Leading icon 18dp, color: On-Primary, gap 8dp
  · Component name: "Buttons/Filled/Rounded/md/Icon"

  Buttons/Filled/Rounded/lg/Icon:
  · Height 48dp, corner full, horizontal padding 32dp
  · bg: Primary, label: On-Primary (16sp medium)
  · Leading icon 20dp, color: On-Primary, gap 8dp
  · Component name: "Buttons/Filled/Rounded/lg/Icon"

  Buttons/Filled/Rect/sm/Icon:
  · Height 32dp, corner 12dp, horizontal padding 16dp
  · bg: Primary, label: On-Primary (12sp medium)
  · Leading icon 18dp, color: On-Primary, gap 8dp
  · Component name: "Buttons/Filled/Rect/sm/Icon"

  Buttons/Filled/Rect/md/Icon:
  · Height 40dp, corner 12dp, horizontal padding 24dp
  · bg: Primary, label: On-Primary (14sp medium)
  · Leading icon 18dp, color: On-Primary, gap 8dp
  · Component name: "Buttons/Filled/Rect/md/Icon"

  Buttons/Filled/Rect/lg/Icon:
  · Height 48dp, corner 12dp, horizontal padding 32dp
  · bg: Primary, label: On-Primary (16sp medium)
  · Leading icon 20dp, color: On-Primary, gap 8dp
  · Component name: "Buttons/Filled/Rect/lg/Icon"

  ─── FilledTonal (12) ───────────────────────────────────────────────────────

  Buttons/FilledTonal/Rounded/sm:
  · Height 32dp, corner full (9999dp), horizontal padding 16dp
  · bg: Secondary Container, label: On-Secondary-Container (12sp medium)
  · Component name: "Buttons/FilledTonal/Rounded/sm"

  Buttons/FilledTonal/Rounded/md:
  · Height 40dp, corner full (9999dp), horizontal padding 24dp
  · bg: Secondary Container, label: On-Secondary-Container (14sp medium)
  · Component name: "Buttons/FilledTonal/Rounded/md"

  Buttons/FilledTonal/Rounded/lg:
  · Height 48dp, corner full (9999dp), horizontal padding 32dp
  · bg: Secondary Container, label: On-Secondary-Container (16sp medium)
  · Component name: "Buttons/FilledTonal/Rounded/lg"

  Buttons/FilledTonal/Rect/sm:
  · Height 32dp, corner 12dp, horizontal padding 16dp
  · bg: Secondary Container, label: On-Secondary-Container (12sp medium)
  · Component name: "Buttons/FilledTonal/Rect/sm"

  Buttons/FilledTonal/Rect/md:
  · Height 40dp, corner 12dp, horizontal padding 24dp
  · bg: Secondary Container, label: On-Secondary-Container (14sp medium)
  · Component name: "Buttons/FilledTonal/Rect/md"

  Buttons/FilledTonal/Rect/lg:
  · Height 48dp, corner 12dp, horizontal padding 32dp
  · bg: Secondary Container, label: On-Secondary-Container (16sp medium)
  · Component name: "Buttons/FilledTonal/Rect/lg"

  Buttons/FilledTonal/Rounded/sm/Icon:
  · Height 32dp, corner full, horizontal padding 16dp
  · bg: Secondary Container, label: On-Secondary-Container (12sp medium)
  · Leading icon 18dp, color: On-Secondary-Container, gap 8dp
  · Component name: "Buttons/FilledTonal/Rounded/sm/Icon"

  Buttons/FilledTonal/Rounded/md/Icon:
  · Height 40dp, corner full, horizontal padding 24dp
  · bg: Secondary Container, label: On-Secondary-Container (14sp medium)
  · Leading icon 18dp, color: On-Secondary-Container, gap 8dp
  · Component name: "Buttons/FilledTonal/Rounded/md/Icon"

  Buttons/FilledTonal/Rounded/lg/Icon:
  · Height 48dp, corner full, horizontal padding 32dp
  · bg: Secondary Container, label: On-Secondary-Container (16sp medium)
  · Leading icon 20dp, color: On-Secondary-Container, gap 8dp
  · Component name: "Buttons/FilledTonal/Rounded/lg/Icon"

  Buttons/FilledTonal/Rect/sm/Icon:
  · Height 32dp, corner 12dp, horizontal padding 16dp
  · bg: Secondary Container, label: On-Secondary-Container (12sp medium)
  · Leading icon 18dp, color: On-Secondary-Container, gap 8dp
  · Component name: "Buttons/FilledTonal/Rect/sm/Icon"

  Buttons/FilledTonal/Rect/md/Icon:
  · Height 40dp, corner 12dp, horizontal padding 24dp
  · bg: Secondary Container, label: On-Secondary-Container (14sp medium)
  · Leading icon 18dp, color: On-Secondary-Container, gap 8dp
  · Component name: "Buttons/FilledTonal/Rect/md/Icon"

  Buttons/FilledTonal/Rect/lg/Icon:
  · Height 48dp, corner 12dp, horizontal padding 32dp
  · bg: Secondary Container, label: On-Secondary-Container (16sp medium)
  · Leading icon 20dp, color: On-Secondary-Container, gap 8dp
  · Component name: "Buttons/FilledTonal/Rect/lg/Icon"

  ─── Outlined (12) ──────────────────────────────────────────────────────────

  Buttons/Outlined/Rounded/sm:
  · Height 32dp, corner full (9999dp), horizontal padding 16dp
  · bg: transparent, border: Outline 1dp, label: Primary (12sp medium)
  · Component name: "Buttons/Outlined/Rounded/sm"

  Buttons/Outlined/Rounded/md:
  · Height 40dp, corner full (9999dp), horizontal padding 24dp
  · bg: transparent, border: Outline 1dp, label: Primary (14sp medium)
  · Component name: "Buttons/Outlined/Rounded/md"

  Buttons/Outlined/Rounded/lg:
  · Height 48dp, corner full (9999dp), horizontal padding 32dp
  · bg: transparent, border: Outline 1dp, label: Primary (16sp medium)
  · Component name: "Buttons/Outlined/Rounded/lg"

  Buttons/Outlined/Rect/sm:
  · Height 32dp, corner 12dp, horizontal padding 16dp
  · bg: transparent, border: Outline 1dp, label: Primary (12sp medium)
  · Component name: "Buttons/Outlined/Rect/sm"

  Buttons/Outlined/Rect/md:
  · Height 40dp, corner 12dp, horizontal padding 24dp
  · bg: transparent, border: Outline 1dp, label: Primary (14sp medium)
  · Component name: "Buttons/Outlined/Rect/md"

  Buttons/Outlined/Rect/lg:
  · Height 48dp, corner 12dp, horizontal padding 32dp
  · bg: transparent, border: Outline 1dp, label: Primary (16sp medium)
  · Component name: "Buttons/Outlined/Rect/lg"

  Buttons/Outlined/Rounded/sm/Icon:
  · Height 32dp, corner full, horizontal padding 16dp
  · bg: transparent, border: Outline 1dp, label: Primary (12sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Component name: "Buttons/Outlined/Rounded/sm/Icon"

  Buttons/Outlined/Rounded/md/Icon:
  · Height 40dp, corner full, horizontal padding 24dp
  · bg: transparent, border: Outline 1dp, label: Primary (14sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Component name: "Buttons/Outlined/Rounded/md/Icon"

  Buttons/Outlined/Rounded/lg/Icon:
  · Height 48dp, corner full, horizontal padding 32dp
  · bg: transparent, border: Outline 1dp, label: Primary (16sp medium)
  · Leading icon 20dp, color: Primary, gap 8dp
  · Component name: "Buttons/Outlined/Rounded/lg/Icon"

  Buttons/Outlined/Rect/sm/Icon:
  · Height 32dp, corner 12dp, horizontal padding 16dp
  · bg: transparent, border: Outline 1dp, label: Primary (12sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Component name: "Buttons/Outlined/Rect/sm/Icon"

  Buttons/Outlined/Rect/md/Icon:
  · Height 40dp, corner 12dp, horizontal padding 24dp
  · bg: transparent, border: Outline 1dp, label: Primary (14sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Component name: "Buttons/Outlined/Rect/md/Icon"

  Buttons/Outlined/Rect/lg/Icon:
  · Height 48dp, corner 12dp, horizontal padding 32dp
  · bg: transparent, border: Outline 1dp, label: Primary (16sp medium)
  · Leading icon 20dp, color: Primary, gap 8dp
  · Component name: "Buttons/Outlined/Rect/lg/Icon"

  ─── Text (12) ──────────────────────────────────────────────────────────────

  Buttons/Text/Rounded/sm:
  · Height 32dp, corner full (9999dp), horizontal padding 16dp
  · bg: transparent, label: Primary (12sp medium)
  · Component name: "Buttons/Text/Rounded/sm"

  Buttons/Text/Rounded/md:
  · Height 40dp, corner full (9999dp), horizontal padding 24dp
  · bg: transparent, label: Primary (14sp medium)
  · Component name: "Buttons/Text/Rounded/md"

  Buttons/Text/Rounded/lg:
  · Height 48dp, corner full (9999dp), horizontal padding 32dp
  · bg: transparent, label: Primary (16sp medium)
  · Component name: "Buttons/Text/Rounded/lg"

  Buttons/Text/Rect/sm:
  · Height 32dp, corner 12dp, horizontal padding 16dp
  · bg: transparent, label: Primary (12sp medium)
  · Component name: "Buttons/Text/Rect/sm"

  Buttons/Text/Rect/md:
  · Height 40dp, corner 12dp, horizontal padding 24dp
  · bg: transparent, label: Primary (14sp medium)
  · Component name: "Buttons/Text/Rect/md"

  Buttons/Text/Rect/lg:
  · Height 48dp, corner 12dp, horizontal padding 32dp
  · bg: transparent, label: Primary (16sp medium)
  · Component name: "Buttons/Text/Rect/lg"

  Buttons/Text/Rounded/sm/Icon:
  · Height 32dp, corner full, horizontal padding 16dp
  · bg: transparent, label: Primary (12sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Component name: "Buttons/Text/Rounded/sm/Icon"

  Buttons/Text/Rounded/md/Icon:
  · Height 40dp, corner full, horizontal padding 24dp
  · bg: transparent, label: Primary (14sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Component name: "Buttons/Text/Rounded/md/Icon"

  Buttons/Text/Rounded/lg/Icon:
  · Height 48dp, corner full, horizontal padding 32dp
  · bg: transparent, label: Primary (16sp medium)
  · Leading icon 20dp, color: Primary, gap 8dp
  · Component name: "Buttons/Text/Rounded/lg/Icon"

  Buttons/Text/Rect/sm/Icon:
  · Height 32dp, corner 12dp, horizontal padding 16dp
  · bg: transparent, label: Primary (12sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Component name: "Buttons/Text/Rect/sm/Icon"

  Buttons/Text/Rect/md/Icon:
  · Height 40dp, corner 12dp, horizontal padding 24dp
  · bg: transparent, label: Primary (14sp medium)
  · Leading icon 18dp, color: Primary, gap 8dp
  · Component name: "Buttons/Text/Rect/md/Icon"

  Buttons/Text/Rect/lg/Icon:
  · Height 48dp, corner 12dp, horizontal padding 32dp
  · bg: transparent, label: Primary (16sp medium)
  · Leading icon 20dp, color: Primary, gap 8dp
  · Component name: "Buttons/Text/Rect/lg/Icon"


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Label only
  ElevatedButton(onPressed: () {}, child: Text('Label'))
  FilledButton(onPressed: () {}, child: Text('Label'))
  FilledButton.tonal(onPressed: () {}, child: Text('Label'))
  OutlinedButton(onPressed: () {}, child: Text('Label'))
  TextButton(onPressed: () {}, child: Text('Label'))

  // With icon
  ElevatedButton.icon(onPressed: () {}, icon: Icon(Icons.add), label: Text('Label'))
  FilledButton.icon(onPressed: () {}, icon: Icon(Icons.add), label: Text('Label'))
  FilledButton.tonalIcon(onPressed: () {}, icon: Icon(Icons.add), label: Text('Label'))
  OutlinedButton.icon(onPressed: () {}, icon: Icon(Icons.add), label: Text('Label'))
  TextButton.icon(onPressed: () {}, icon: Icon(Icons.add), label: Text('Label'))

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// Filled/Rounded/md (default)
FilledButton(
  onPressed: () {},
  style: FilledButton.styleFrom(
    minimumSize: Size(0, AppButtonSize.md), // 40dp
    shape: StadiumBorder(), // AppRadius.full
  ),
  child: const Text('Save'),
)

// Filled/Rect/md
FilledButton(
  onPressed: () {},
  style: FilledButton.styleFrom(
    minimumSize: Size(0, AppButtonSize.md), // 40dp
    shape: RoundedRectangleBorder(
      borderRadius: BorderRadius.circular(AppRadius.sm), // 12dp
    ),
  ),
  child: const Text('Save'),
)

// Filled/Rounded/sm
FilledButton(
  onPressed: () {},
  style: FilledButton.styleFrom(
    minimumSize: Size(0, AppButtonSize.sm), // 32dp
    shape: StadiumBorder(),
  ),
  child: const Text('Save'),
)

// Filled/Rounded/lg
FilledButton(
  onPressed: () {},
  style: FilledButton.styleFrom(
    minimumSize: Size(0, AppButtonSize.lg), // 48dp
    shape: StadiumBorder(),
  ),
  child: const Text('Save'),
)

// Filled/Rounded/md/Icon
FilledButton.icon(
  onPressed: () {},
  style: FilledButton.styleFrom(
    minimumSize: Size(0, AppButtonSize.md),
    shape: StadiumBorder(),
  ),
  icon: Icon(Icons.add, size: AppIconSize.sm), // 18dp
  label: const Text('Add'),
)

// FilledTonal / Outlined / Text — same pattern
FilledButton.tonal(onPressed: () {}, child: const Text('Save draft'))
FilledButton.tonalIcon(onPressed: () {}, icon: Icon(Icons.save), label: const Text('Save draft'))
OutlinedButton(onPressed: () {}, child: const Text('Cancel'))
OutlinedButton.icon(onPressed: () {}, icon: Icon(Icons.close), label: const Text('Cancel'))
TextButton(onPressed: () {}, child: const Text('More'))
TextButton.icon(onPressed: () {}, icon: Icon(Icons.arrow_forward), label: const Text('More'))

// Disabled
FilledButton(onPressed: null, child: const Text('Disabled'))
```
