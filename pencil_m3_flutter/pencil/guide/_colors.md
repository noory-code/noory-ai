# Colors

## M3 links

| Page | URL |
|--------|-----|
| Color System | https://m3.material.io/styles/color/overview |
| Color Roles | https://m3.material.io/styles/color/roles |

---

## 3-layer color architecture

```
Layer 1 — Semantic Color Palette     (SemanticColorPalette)
  primary/0~100, secondary/0~100, ...
  → Raw hex values. Never used directly in UI.

       ↓ assign roles

Layer 2 — Theme Colors               (ThemeColors)
  primary = SemanticColorPalette.primary40
  error   = SemanticColorPalette.error40
  → Names what each color is for. Feeds ThemeData.

       ↓ apply the theme

Layer 3 — Material Color Scheme      (AppTheme → colorScheme)
  MaterialApp(theme: AppTheme.light, darkTheme: AppTheme.dark)
  → Widgets read Theme.of(context).colorScheme.primary.
```

---

## Layer 1 — Semantic Color Palette

**File**: `lib/src/semantic_color_palette.dart` → `SemanticColorPalette`

Raw palette values. 6 hues × 13 tones, plus 11 more neutral tones for the surface
containers = 89 constants.

```dart
// Never use these directly in UI code
SemanticColorPalette.primary40   // #B3006A
SemanticColorPalette.neutral99   // #FFFBFF
SemanticColorPalette.error80     // #FFB4AB
```

| Palette | Range | Example |
|--------|------|------|
| primary | 0~100 | #000000 → #FFFFFF |
| secondary | 0~100 | #000000 → #FFFFFF |
| tertiary | 0~100 | #000000 → #FFFFFF |
| neutral | 0~100 | #000000 → #FFFFFF |
| neutralVariant | 0~100 | #000000 → #FFFFFF |
| error | 0~100 | #000000 → #FFFFFF |

---

## Layer 2 — Theme Colors

**File**: `lib/src/theme_colors.dart` → `ThemeColors`

Assigns the Layer 1 palette values to roles for each theme. `AppTheme` reads it; UI code does not use it directly.

```dart
// Layer 2 (read inside AppTheme)
ThemeColors.light.primary    // SemanticColorPalette.primary40
ThemeColors.light.surface    // SemanticColorPalette.neutral99
ThemeColors.dark.error       // SemanticColorPalette.error80

// Do not use in UI code — go through colorScheme
```

---

## Layer 3 — Color Scheme (what you use)

**File**: `lib/src/theme.dart` → `AppTheme`

### Set up MaterialApp

```dart
MaterialApp(
  theme: AppTheme.light,
  darkTheme: AppTheme.dark,
  themeMode: ThemeMode.system,
  ...
)
```

### Read colors in a widget

```dart
final cs = Theme.of(context).colorScheme;

// Primary
cs.primary                  // $primary
cs.onPrimary                // $onPrimary
cs.primaryContainer         // $primaryContainer
cs.onPrimaryContainer       // $onPrimaryContainer
cs.primaryFixed             // $primaryFixed
cs.primaryFixedDim          // $primaryFixedDim
cs.onPrimaryFixed           // $onPrimaryFixed
cs.onPrimaryFixedVariant    // $onPrimaryFixedVariant

// Secondary
cs.secondary                // $secondary
cs.onSecondary              // $onSecondary
cs.secondaryContainer       // $secondaryContainer
cs.onSecondaryContainer     // $onSecondaryContainer
cs.secondaryFixed           // $secondaryFixed
cs.secondaryFixedDim        // $secondaryFixedDim
cs.onSecondaryFixed         // $onSecondaryFixed
cs.onSecondaryFixedVariant  // $onSecondaryFixedVariant

// Tertiary
cs.tertiary                 // $tertiary
cs.onTertiary               // $onTertiary
cs.tertiaryContainer        // $tertiaryContainer
cs.onTertiaryContainer      // $onTertiaryContainer
cs.tertiaryFixed            // $tertiaryFixed
cs.tertiaryFixedDim         // $tertiaryFixedDim
cs.onTertiaryFixed          // $onTertiaryFixed
cs.onTertiaryFixedVariant   // $onTertiaryFixedVariant

// Error
cs.error                    // $error
cs.onError                  // $onError
cs.errorContainer           // $errorContainer
cs.onErrorContainer         // $onErrorContainer

// Surface — pick by level
cs.surface                  // $surface (default)
cs.surfaceDim               // $surfaceDim (dimmer surface)
cs.surfaceBright            // $surfaceBright (brighter surface)
cs.surfaceContainerLowest   // $surfaceContainerLowest
cs.surfaceContainerLow      // $surfaceContainerLow
cs.surfaceContainer         // $surfaceContainer
cs.surfaceContainerHigh     // $surfaceContainerHigh
cs.surfaceContainerHighest  // $surfaceContainerHighest
cs.onSurface                // $onSurface
cs.onSurfaceVariant         // $onSurfaceVariant

// Outline
cs.outline                  // $outline
cs.outlineVariant           // $outlineVariant

// Inverse / Utility
cs.inverseSurface           // $inverseSurface
cs.onInverseSurface         // $inverseOnSurface
cs.inversePrimary           // $inversePrimary
cs.shadow                   // $shadow
cs.scrim                    // $scrim
cs.surfaceTint              // $surfaceTint
```

---

## Pencil token → Flutter code

> Based on the M3 ColorScheme tokens defined in `material-design-guide.lib.pen`.

### Primary

| Pencil token | Flutter access |
|------------|--------------|
| `$primary` | `colorScheme.primary` |
| `$onPrimary` | `colorScheme.onPrimary` |
| `$primaryContainer` | `colorScheme.primaryContainer` |
| `$onPrimaryContainer` | `colorScheme.onPrimaryContainer` |
| `$primaryFixed` | `colorScheme.primaryFixed` |
| `$primaryFixedDim` | `colorScheme.primaryFixedDim` |
| `$onPrimaryFixed` | `colorScheme.onPrimaryFixed` |
| `$onPrimaryFixedVariant` | `colorScheme.onPrimaryFixedVariant` |

### Secondary

| Pencil token | Flutter access |
|------------|--------------|
| `$secondary` | `colorScheme.secondary` |
| `$onSecondary` | `colorScheme.onSecondary` |
| `$secondaryContainer` | `colorScheme.secondaryContainer` |
| `$onSecondaryContainer` | `colorScheme.onSecondaryContainer` |
| `$secondaryFixed` | `colorScheme.secondaryFixed` |
| `$secondaryFixedDim` | `colorScheme.secondaryFixedDim` |
| `$onSecondaryFixed` | `colorScheme.onSecondaryFixed` |
| `$onSecondaryFixedVariant` | `colorScheme.onSecondaryFixedVariant` |

### Tertiary

| Pencil token | Flutter access |
|------------|--------------|
| `$tertiary` | `colorScheme.tertiary` |
| `$onTertiary` | `colorScheme.onTertiary` |
| `$tertiaryContainer` | `colorScheme.tertiaryContainer` |
| `$onTertiaryContainer` | `colorScheme.onTertiaryContainer` |
| `$tertiaryFixed` | `colorScheme.tertiaryFixed` |
| `$tertiaryFixedDim` | `colorScheme.tertiaryFixedDim` |
| `$onTertiaryFixed` | `colorScheme.onTertiaryFixed` |
| `$onTertiaryFixedVariant` | `colorScheme.onTertiaryFixedVariant` |

### Error

| Pencil token | Flutter access |
|------------|--------------|
| `$error` | `colorScheme.error` |
| `$onError` | `colorScheme.onError` |
| `$errorContainer` | `colorScheme.errorContainer` |
| `$onErrorContainer` | `colorScheme.onErrorContainer` |

### Surface

| Pencil token | Flutter access | Notes |
|------------|--------------|------|
| `$surface` | `colorScheme.surface` | |
| `$onSurface` | `colorScheme.onSurface` | |
| `$surfaceDim` | `colorScheme.surfaceDim` | dimmer than surface |
| `$surfaceBright` | `colorScheme.surfaceBright` | brighter than surface |
| `$surfaceContainerLowest` | `colorScheme.surfaceContainerLowest` | |
| `$surfaceContainerLow` | `colorScheme.surfaceContainerLow` | |
| `$surfaceContainer` | `colorScheme.surfaceContainer` | |
| `$surfaceContainerHigh` | `colorScheme.surfaceContainerHigh` | |
| `$surfaceContainerHighest` | `colorScheme.surfaceContainerHighest` | |
| `$onSurfaceVariant` | `colorScheme.onSurfaceVariant` | |

### Outline

| Pencil token | Flutter access |
|------------|--------------|
| `$outline` | `colorScheme.outline` |
| `$outlineVariant` | `colorScheme.outlineVariant` |

### Inverse / Utility

| Pencil token | Flutter access |
|------------|--------------|
| `$inverseSurface` | `colorScheme.inverseSurface` |
| `$inverseOnSurface` | `colorScheme.onInverseSurface` |
| `$inversePrimary` | `colorScheme.inversePrimary` |
| `$shadow` | `colorScheme.shadow` |
| `$scrim` | `colorScheme.scrim` |
| `$surfaceTint` | `colorScheme.surfaceTint` |

> `$primary/40` → `SemanticColorPalette.primary40` (Layer 1, do not reference directly)

---

## Pencil Prompt — Flutter Material Colors Palette

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Flutter Material Colors Palette" frame in Pencil.
Colors: use the palette tokens in material-design-guide.lib.pen ($grey:50~$grey:900, etc.)

Reference: https://m3.material.io/styles/color/the-color-system/key-colors-tones

---

## Frame settings
- Name: "Flutter Material Colors Palette"
- Background: Surface
- Layout: vertical, section gap 24px, horizontal padding 40px

---

## Hue list (19, stacked vertically)

Each hue row:
- Label text (hue name, 14px, On-Surface)
- A horizontal row of color chips (10 shades: 50, 100, 200, 300, 400, 500, 600, 700, 800, 900), each chip 48×48dp
- A horizontal row of accent chips (where they exist: 100, 200, 400, 700), each chip 48×48dp

Hues:
Red / Pink / Purple / Deep Purple / Indigo / Blue / Light Blue / Cyan / Teal / Green / Light Green / Lime / Yellow / Amber / Orange / Deep Orange / Brown / Grey / Blue Grey

Each chip:
- Background: the palette color
- Text: shade number (11px, white on dark chips, black on light chips)

---

## Pencil Prompt — Semantic Color Palette

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Semantic Color Palette" frame in Pencil.
Colors: use the palette tokens in material-design-guide.lib.pen ($primary/0~$primary/100, etc.)

Reference: https://m3.material.io/styles/color/the-color-system/key-colors-tones

---

## Frame settings
- Name: "Semantic Color Palette"
- Background: Surface
- Layout: vertical, section gap 32px, horizontal padding 40px

---

## Section 1 — Seed Color
- Color chip (48×48dp) + label "Seed Color" + hex value text
- Chip background: $seed

---

## Section 2 — Palette groups (6)

Groups: Primary / Secondary / Tertiary / Error / Neutral / Neutral Variant

Each group:
- Group label (16px, 600, On-Surface)
- A horizontal row of color chips (13 tones: 0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 99, 100), each chip 48×48dp
- Chip background: the palette token ($primary/0, $primary/10, ...)
- Chip text: tone number (11px, white on dark chips, black on light chips)

---

## Pencil Prompt — Material Color Scheme

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Material Color Scheme" frame in Pencil.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, etc.)

Reference: https://m3.material.io/styles/color/roles

---

## Frame settings
- Name: "Material Color Scheme"
- Background: Surface
- Layout: vertical, horizontal padding 40px

---

## Header row
- Background: Surface Container Highest
- 7 columns: Token / light / dark / light-mc / dark-mc / light-hc / dark-hc
- Text: 12px, On-Surface

---

## Token rows (46 + 5 dividers)

Each row: token name text + 6 color chips (one per theme)

**Primary group (8 rows)**
primary / onPrimary / primaryContainer / onPrimaryContainer /
primaryFixed / primaryFixedDim / onPrimaryFixed / onPrimaryFixedVariant

Divider (8dp)

**Secondary group (8 rows)**
secondary / onSecondary / secondaryContainer / onSecondaryContainer /
secondaryFixed / secondaryFixedDim / onSecondaryFixed / onSecondaryFixedVariant

Divider

**Tertiary group (8 rows)**
tertiary / onTertiary / tertiaryContainer / onTertiaryContainer /
tertiaryFixed / tertiaryFixedDim / onTertiaryFixed / onTertiaryFixedVariant

Divider

**Error group (4 rows)**
error / onError / errorContainer / onErrorContainer

Divider

**Surface group (11 rows)**
surface / onSurface / onSurfaceVariant / outline / outlineVariant /
inverseSurface / inverseOnSurface / inversePrimary / shadow / scrim / surfaceTint

Divider

**Surface Container group (7 rows)**
surfaceDim / surfaceBright / surfaceContainerLowest / surfaceContainerLow /
surfaceContainer / surfaceContainerHigh / surfaceContainerHighest

Each chip (40×32dp):
- Background: the token color in that theme
- No text

---

## Pencil Prompt — Color System Guide

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Color System Guide" frame in Pencil.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/styles/color/overview

---

## Frame settings
- Name: "Color System Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Color System"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · 3-Layer Color Architecture"  (14px, On-Surface-Variant)
- Link: "m3.material.io/styles/color/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — 3-Layer Architecture
- Subheading: "3-Layer Architecture"  (20px, 600)
- 3 boxes stacked vertically (connected by arrows):

  ┌─ Layer 1 — Semantic Color Palette ──────────────┐
  │  SemanticColorPalette.primary40 ...             │
  │  Raw hex values. Never used directly in UI.     │
  │  bg: Surface Container                          │
  └────────────────────────↓────────────────────────┘

  ┌─ Layer 2 — Theme Colors ────────────────────────┐
  │  ThemeColors.light.primary = primary40          │
  │  Assigns role names. Feeds ThemeData.           │
  │  bg: Secondary Container                        │
  └────────────────────────↓────────────────────────┘

  ┌─ Layer 3 — Color Scheme (what you use) ─────┐
  │  Theme.of(context).colorScheme.primary      │
  │  Widgets always go through colorScheme.     │
  │  bg: Primary Container                      │
  └─────────────────────────────────────────────┘

---

## Section 3 — Color Roles
- Subheading: "Color Roles"  (20px, 600)
- Color chip grid (4 columns), each chip 80×48dp:

  Row 1:  Primary / On-Primary / Primary Container / On-Primary Container
  Row 2:  Primary Fixed / Primary Fixed Dim / On-Primary Fixed / On-Primary Fixed Variant
  Row 3:  Secondary / On-Secondary / Secondary Container / On-Secondary Container
  Row 4:  Secondary Fixed / Secondary Fixed Dim / On-Secondary Fixed / On-Secondary Fixed Variant
  Row 5:  Tertiary / On-Tertiary / Tertiary Container / On-Tertiary Container
  Row 6:  Tertiary Fixed / Tertiary Fixed Dim / On-Tertiary Fixed / On-Tertiary Fixed Variant
  Row 7:  Error / On-Error / Error Container / On-Error Container
  Row 8:  Surface / On-Surface / Surface Dim / Surface Bright
  Row 9:  Surface Container Lowest / Surface Container Low / Surface Container / Surface Container High
  Row 10: Surface Container Highest / On-Surface-Variant / Outline / Outline Variant
  Row 11: Inverse Surface / On-Inverse Surface / Inverse Primary / Surface Tint
  Row 12: Shadow / Scrim / — / —

  Each chip:
  - Background: the color token
  - Text: the matching On color token  (12px)
  - Text content: token name

---

## Section 4 — Flutter usage
- Subheading: "Flutter Usage"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Set up MaterialApp
  MaterialApp(
    theme: AppTheme.light,
    darkTheme: AppTheme.dark,
    themeMode: ThemeMode.system,
  )

  // Read colors in a widget
  final cs = Theme.of(context).colorScheme;
  Container(color: cs.primary)
  Text('Hello', style: TextStyle(color: cs.onSurface))
  Card(color: cs.surfaceContainerHighest)
