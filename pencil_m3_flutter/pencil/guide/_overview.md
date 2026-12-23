# Overview — Flutter Design Guide

## Files in this folder

### Token and system guides (`_` prefix)

| File | Contents |
|------|------|
| `_colors.md` | Color System — 3-layer architecture, how to use ColorScheme |
| `_typography.md` | Typography — the 15 styles of the M3 Type Scale |
| `_spacing.md` | Spacing — 8dp grid tokens |
| `_radius.md` | Border Radius — M3 Shape Scale |
| `_elevation.md` | Elevation — 5 levels + Tonal Overlay |
| `_icon-size.md` | Icon Size — 5 size tokens |
| `_opacity.md` | Opacity — State Layer Opacity |
| `_thickness.md` | Thickness — Border / Divider thickness token |

### Component guides (31)

| File | Component |
|------|---------|
| `badge.md` | Badge |
| `bottom-app-bar.md` | Bottom App Bar |
| `bottom-sheets.md` | Bottom Sheet |
| `buttons.md` | Filled / Outlined / Text / Elevated Button |
| `cards.md` | Card |
| `carousel.md` | Carousel |
| `checkbox.md` | Checkbox |
| `chips.md` | Chip |
| `date-pickers.md` | Date Picker |
| `dialogs.md` | Dialog |
| `divider.md` | Divider |
| `fab.md` | Floating Action Button |
| `icon-buttons.md` | Icon Button |
| `lists.md` | List / ListTile |
| `menus.md` | Menu |
| `navigation-bar.md` | Navigation Bar |
| `navigation-drawer.md` | Navigation Drawer |
| `navigation-rail.md` | Navigation Rail |
| `progress-indicators.md` | Progress Indicator |
| `radio-button.md` | Radio Button |
| `search.md` | Search Bar |
| `segmented-buttons.md` | Segmented Button |
| `side-sheets.md` | Side Sheet |
| `sliders.md` | Slider |
| `snackbar.md` | Snackbar |
| `switch.md` | Switch |
| `tabs.md` | Tab Bar |
| `text-fields.md` | Text Field |
| `time-pickers.md` | Time Picker |
| `tooltips.md` | Tooltip |
| `top-app-bar.md` | Top App Bar |

---

## How to use the Pencil guides

### Step 1 — Load the library

In the Pencil app, add `material-design-guide.lib.pen` as a library.
It defines the M3 Color Scheme tokens (`$primary`, `$surface`, etc.) and the Typography tokens.

### Step 2 — Copy the prompt

Copy the contents of the **"Pencil Prompt"** section of a guide file.

### Step 3 — Run Pencil AI

Paste the prompt into the Pencil AI panel → the guide frame is generated.

---

## Using the guides in Flutter code

See the **"Flutter Usage"** section of each guide file.

`<app>` is your app's pub package name, and `<appname>_ui.dart` is the barrel file `pmf-init` generates.
The path below assumes the default output location, `lib/src/design/`.

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

// Colors
final cs = Theme.of(context).colorScheme;

// Typography
final tt = Theme.of(context).textTheme;

// Tokens
AppSpacing.base      // 12dp
AppRadius.md         // 16dp
AppElevation.level1  // 1dp
AppIconSize.md       // 24dp
AppOpacity.hover     // 0.08
```

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the Overview frame.

---

Follow the instructions below to create the "Design Guide — Overview" frame in Pencil.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

---

## Frame settings
- Name: "Design Guide — Overview"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Flutter Design Guide"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · Design system + Pencil guides"  (14px, On-Surface-Variant)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — Workflow
- Subheading: "How to use"  (20px, 600)
- 3 steps in a horizontal row, gap 24px, each step card (bg: Surface Container, radius 12dp, padding 20dp):

  ┌─ Step 1 ───────────────┐
  │  Load the library      │
  │  material-design-      │
  │  guide.lib.pen         │
  │  Add to Pencil         │
  └────────────────────────┘

  ┌─ Step 2 ─────────────────┐
  │  Copy the prompt         │
  │  Copy the                │
  │  "Pencil Prompt" section │
  │  of a guide/*.md file    │
  └──────────────────────────┘

  ┌─ Step 3 ───────────────┐
  │  Run Pencil AI         │
  │  Paste into AI panel   │
  │  → frame is generated  │
  └────────────────────────┘

---

## Section 3 — Token and system guides
- Subheading: "Token & System Guides"  (20px, 600)
- 8 items in a 2-column grid, each card (bg: Surface Container, radius 8dp, padding 16dp):

  · Colors — 3-layer Color System
  · Typography — M3 Type Scale
  · Spacing — 8dp grid
  · Border Radius — Shape Scale
  · Elevation — 5 levels
  · Icon Size — 5 sizes
  · Opacity — State Layer
  · Thickness — Border / Divider thickness

---

## Section 4 — Flutter integration
- Subheading: "Flutter Usage"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  import 'package:<app>/src/design/<appname>_ui.dart';

  // Set up MaterialApp
  MaterialApp(
    theme:     AppTheme.light,
    darkTheme: AppTheme.dark,
  )

  // Colors / typography
  final cs = Theme.of(context).colorScheme;
  final tt = Theme.of(context).textTheme;

  // Tokens
  AppSpacing.base      // 12dp
  AppRadius.md         // 16dp
  AppElevation.level1  // 1dp
  AppIconSize.md       // 24dp
  AppOpacity.hover     // 0.08
