# Navigation Rail

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/navigation-rail/overview |
| Guidelines | https://m3.material.io/components/navigation-rail/guidelines |
| Specs | https://m3.material.io/components/navigation-rail/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Navigation Rail | `NavigationRail` |

## When to use it

- When tablet (medium) screens need vertical side navigation
- To show 3–7 destinations as icons in a narrow vertical rail
- To carry a mobile NavigationBar over to large screens
- To give the content the most room while navigation stays reachable

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | **Do not use** → use NavigationBar |
| Tablet (medium) | **Use NavigationRail** — vertical rail on the left |
| Desktop/Web (expanded) | **Switch to NavigationDrawer**, or keep an extended Rail |

> The heart of the M3 canonical layouts: compact=Bar, medium=Rail, expanded=Drawer

## Variants

- **Icon only** — icons only
- **Icon + label** — label below the icon
- **With FAB** — FAB at the top

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Navigation Rail Guide" frame in Pencil.
Draw everything inside this single "Navigation Rail Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/navigation-rail/overview

---

## Frame settings
- Name: "Navigation Rail Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Navigation Rail"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · navigation-rail"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/navigation-rail/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · When tablet screens need vertical side navigation
  · To show 3–7 destinations in a narrow vertical rail
  · To carry a mobile NavigationBar over to large screens

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 3 variants side by side, gap 24px (each variant is a vertical rail)

  ┌─ Icon only ──────────────────────────────┐
  │  width: 80dp, height: 400dp              │
  │  Background: Surface (Surface)           │
  │  4 destinations stacked, vgap 4dp        │
  │  active indicator: 56×32dp               │
  │    bg: Secondary Container, corner 16dp  │
  │    icon: 24dp, On-Surface                │
  │  inactive icon: 24dp, On-Surface-Variant │
  └──────────────────────────────────────────┘

  ┌─ Icon + Label ──────────────────────┐
  │  width: 80dp, height: 400dp         │
  │  4 destinations (icon + 12sp label) │
  │  active: indicator + bold label     │
  │  inactive: icon + regular label     │
  └─────────────────────────────────────┘

  ┌─ With FAB ────────────────────────┐
  │  width: 80dp, height: 400dp       │
  │  Top: Extended FAB (optional)     │
  │  Below: destination list          │
  └───────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Icon + Label Rail large and connect numbered labels:
  1. Container — width 80dp, surfaceContainerLow background, full height
  2. FAB area (optional) — leading area at the top
  3. Active indicator — 56×32dp, secondaryContainer, corner 16dp
  4. Icon — 24dp (active: onSecondaryContainer, inactive: onSurfaceVariant)
  5. Label — labelMedium (active: onSurface, inactive: onSurfaceVariant)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property                | Value                | Token                            |
  |-------------------------|----------------------|----------------------------------|
  | Width                   | 80 dp (min)          | —                                |
  | Active indicator size   | 56 × 32 dp           | —                                |
  | Active indicator corner | 16 dp                | —                                |
  | Icon size               | 24 dp                | AppIconSize.md                   |
  | Label TextStyle         | labelMedium          | textTheme.labelMedium            |
  | Destination count       | 3–7                  | —                                |
  | Container bg            | surfaceContainerLow  | colorScheme.surfaceContainerLow  |
  | Active indicator bg     | secondaryContainer   | colorScheme.secondaryContainer   |
  | Active icon color       | onSecondaryContainer | colorScheme.onSecondaryContainer |
  | Inactive icon color     | onSurfaceVariant     | colorScheme.onSurfaceVariant     |
  | Active label color      | onSurface            | colorScheme.onSurface            |
  | Inactive label color    | onSurfaceVariant     | colorScheme.onSurfaceVariant     |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Not used                   │
  │  → Use NavigationBar        │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Use NavigationRail         │
  │  → NavigationRail           │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ───────────┐
  │  Switch to Drawer or keep Rail │
  │  → NavigationDrawer            │
  └────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Navigation Rail Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  NavigationRail/Default — FAB none:
  · Component name: "NavigationRail/Default"
  · Width: 80dp, height: full screen
  · Background: Surface Container Low
  · Indicator: Secondary Container, 56×32dp, corner 16dp
  · Icon: 24dp (selected: On-Secondary-Container / unselected: On-Surface-Variant)
  · Label: 12sp, icon bottom

  NavigationRail/WithFAB — with a FAB at the top:
  · Component name: "NavigationRail/WithFAB"
  · Same structure, plus a FAB area at the top
  · FAB: 56×56dp, Primary Container, corner 16dp


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  NavigationRail(
    selectedIndex: _selectedIndex,
    onDestinationSelected: (index) {
      setState(() => _selectedIndex = index);
    },
    labelType: NavigationRailLabelType.all,
    destinations: const [
      NavigationRailDestination(
        icon: Icon(Icons.home_outlined),
        selectedIcon: Icon(Icons.home),  // shown when selected
        label: Text('Home'),
      ),
      NavigationRailDestination(
        icon: Icon(Icons.explore_outlined),
        selectedIcon: Icon(Icons.explore),
        label: Text('Explore'),
      ),
    ],
  )

---

## Flutter Usage

> With `AppTheme` applied, `NavigationRail` takes its colors from `colorScheme`.
> Set `backgroundColor` or `indicatorColor` yourself only to **customize**.

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

// Basic — colors come from the theme
NavigationRail(
  selectedIndex: _selectedIndex,
  labelType: NavigationRailLabelType.all,
  onDestinationSelected: (index) => setState(() => _selectedIndex = index),
  destinations: [
    NavigationRailDestination(
      icon: Icon(Icons.home_outlined, size: AppIconSize.md),
      selectedIcon: Icon(Icons.home, size: AppIconSize.md),
      label: Text('Home'),
    ),
  ],
)

// Customized — when you must set the colors yourself
final cs = Theme.of(context).colorScheme;

NavigationRail(
  selectedIndex: _selectedIndex,
  backgroundColor: cs.surfaceContainerLow,
  indicatorColor: cs.secondaryContainer,
  labelType: NavigationRailLabelType.all,
  onDestinationSelected: (index) {
    setState(() => _selectedIndex = index);
  },
  leading: FloatingActionButton(
    elevation: AppElevation.level2,
    backgroundColor: cs.primaryContainer,
    foregroundColor: cs.onPrimaryContainer,
    onPressed: () {},
    child: Icon(Icons.add, size: AppIconSize.md),
  ),
  destinations: [
    NavigationRailDestination(
      icon: Icon(Icons.home_outlined, size: AppIconSize.md),
      selectedIcon: Icon(Icons.home, size: AppIconSize.md),
      label: Text('Home'),
    ),
    NavigationRailDestination(
      icon: Icon(Icons.explore_outlined, size: AppIconSize.md),
      selectedIcon: Icon(Icons.explore, size: AppIconSize.md),
      label: Text('Explore'),
    ),
  ],
)
```
