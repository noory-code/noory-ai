# Navigation Drawer

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/navigation-drawer/overview |
| Guidelines | https://m3.material.io/components/navigation-drawer/guidelines |
| Specs | https://m3.material.io/components/navigation-drawer/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Modal drawer | `Drawer` + `NavigationDrawer` |
| Permanent drawer | `NavigationDrawer` (always visible) |

## When to use it

- When there are 5 or more destinations, or a complex hierarchy
- To give access to all top-level destinations in one place
- To keep rarely used destinations hidden until they are needed

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Modal Drawer (opened from the hamburger menu) |
| Tablet (medium) | Prefer NavigationRail; keep a Modal Drawer if needed |
| Desktop/Web (expanded) | **Permanent Drawer** — always visible, fixed next to the content |

## Variants

- **Modal** — slides in, closed by tapping the scrim
- **Permanent** — always fixed at the side (large screens)
- **Dismissible** — can be hidden on scroll

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Navigation Drawer Guide" frame in Pencil.
Draw everything inside this single "Navigation Drawer Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/navigation-drawer/overview

---

## Frame settings
- Name: "Navigation Drawer Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Navigation Drawer"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · navigation-drawer"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/navigation-drawer/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · When there are 5 or more destinations, or a complex hierarchy
  · To give access to all top-level destinations in one place
  · To keep rarely used destinations hidden until they are needed

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 2 variants side by side, gap 24px

  ┌─ Modal Drawer ──────────────────────────────┐
  │  Full screen (360×800dp)                    │
  │  Left: Drawer panel (280×800dp)             │
  │    Background: Surface (Surface)            │
  │    Top margin: 12dp                         │
  │    Title area: "App Name" (24sp)            │
  │    5 destination items:                     │
  │      active: bg Secondary Container, h 56dp │
  │      label + icon, left-aligned             │
  │  Right: scrim (#000 32%)                    │
  └─────────────────────────────────────────────┘

  ┌─ Permanent Drawer ─────────────────┐
  │  Full screen (1024×800dp)          │
  │  Left: Drawer (280dp, h full)      │
  │    Always visible and fixed        │
  │    Background: Surface             │
  │  Right: main content area (744dp)  │
  └────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Modal Drawer large and connect numbered labels:
  1. Container — width 280dp, surfaceContainerLow
  2. Header (optional) — titleSmall, onSurfaceVariant
  3. Destination item — height 56dp, hpad 28dp
  4. Active indicator — secondaryContainer, corner 28dp
  5. Destination icon — 24dp (active: onSecondaryContainer, inactive: onSurfaceVariant)
  6. Destination label — labelLarge (active: onSecondaryContainer, inactive: onSurfaceVariant)
  7. Divider — separates groups (optional)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property            | Value                | Token                            |
  |---------------------|----------------------|----------------------------------|
  | Width               | 280–360 dp           | —                                |
  | Item height         | 56 dp                | —                                |
  | Horizontal padding  | 12 dp                | —                                |
  | Icon size           | 24 dp                | AppIconSize.md                   |
  | Label TextStyle     | labelLarge           | textTheme.labelLarge             |
  | Header TextStyle    | titleSmall           | textTheme.titleSmall             |
  | Header height (opt) | 48–88 dp             | —                                |
  | Container bg        | surfaceContainerLow  | colorScheme.surfaceContainerLow  |
  | Active indicator    | secondaryContainer   | colorScheme.secondaryContainer   |
  | Active icon color   | onSecondaryContainer | colorScheme.onSecondaryContainer |
  | Active label color  | onSecondaryContainer | colorScheme.onSecondaryContainer |
  | Inactive icon/label | onSurfaceVariant     | colorScheme.onSurfaceVariant     |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Modal Drawer slides in     │
  │  → Scaffold.drawer          │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Prefer NavigationRail      │
  │  → NavigationRail           │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Fixed Permanent Drawer     │
  │  → NavigationDrawer (perm)  │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Navigation Drawer Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  NavigationDrawer/Modal — modal drawer with scrim:
  · Component name: "NavigationDrawer/Modal"
  · Width: 360dp, height: full screen
  · Background: Surface Container Low
  · Top right corner: 16dp
  · Headline: 14sp, On-Surface-Variant
  · Item height: 56dp, horizontal padding: 28dp
  · Selected indicator: Secondary Container, corner 28dp
  · Icon: 24dp, label: 14sp

  NavigationDrawer/Persistent — always fixed drawer:
  · Component name: "NavigationDrawer/Persistent"
  · Same structure, no scrim
  · Always visible next to the content area


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  Scaffold(
    drawer: NavigationDrawer(
      selectedIndex: _selectedIndex,
      onDestinationSelected: (index) {
        setState(() => _selectedIndex = index);
        Navigator.pop(context);
      },
      children: const [
        NavigationDrawerDestination(
          icon: Icon(Icons.home),
          label: Text('Home'),
        ),
        NavigationDrawerDestination(
          icon: Icon(Icons.explore),
          label: Text('Explore'),
        ),
      ],
    ),
  )

---

## Flutter Usage

> With `AppTheme` applied, `NavigationDrawer` takes its colors from `colorScheme`.
> Set `backgroundColor` or `indicatorColor` yourself only to **customize**.

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

// Basic — colors come from the theme
Scaffold(
  drawer: NavigationDrawer(
    selectedIndex: _selectedIndex,
    onDestinationSelected: (index) {
      setState(() => _selectedIndex = index);
      Navigator.pop(context);
    },
    children: [
      NavigationDrawerDestination(
        icon: Icon(Icons.home_outlined, size: AppIconSize.md),
        label: Text('Home'),
      ),
    ],
  ),
)

// Customized — when you must set the colors yourself
final cs = Theme.of(context).colorScheme;

Scaffold(
  drawer: NavigationDrawer(
    selectedIndex: _selectedIndex,
    backgroundColor: cs.surfaceContainerLow,
    indicatorColor: cs.secondaryContainer,
    onDestinationSelected: (index) {
      setState(() => _selectedIndex = index);
      Navigator.pop(context);
    },
    children: [
      Padding(
        padding: EdgeInsets.fromLTRB(AppSpacing.base, AppSpacing.md, AppSpacing.base, AppSpacing.sm),
        child: Text('App name', style: Theme.of(context).textTheme.titleSmall),
      ),
      NavigationDrawerDestination(
        icon: Icon(Icons.home_outlined, size: AppIconSize.md),
        label: Text('Home'),
      ),
      NavigationDrawerDestination(
        icon: Icon(Icons.explore_outlined, size: AppIconSize.md),
        label: Text('Explore'),
      ),
    ],
  ),
)
```
