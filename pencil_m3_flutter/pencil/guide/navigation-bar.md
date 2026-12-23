# Navigation Bar

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/navigation-bar/overview |
| Guidelines | https://m3.material.io/components/navigation-bar/guidelines |
| Specs | https://m3.material.io/components/navigation-bar/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Navigation Bar (M3) | `NavigationBar` |
| (M2 legacy) | `BottomNavigationBar` |

## When to use it

- To switch between 3–5 top-level destinations of equal importance
- When users move between tabs often and their contents are independent
- When you need primary navigation that always shows at the bottom

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | **Use NavigationBar** — fixed at the bottom |
| Tablet (medium) | **Replace with NavigationRail** — vertical side rail |
| Desktop/Web (expanded) | **Replace with NavigationDrawer** — fixed side drawer |

> M3 Canonical Layout: compact → NavigationBar, medium → NavigationRail, expanded → NavigationDrawer

## Variants

- **Baseline** — the standard navigation bar
- **Flexible** (M3 Expressive) — shorter and more flexible

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Navigation Bar Guide" frame in Pencil.
Draw everything inside this single "Navigation Bar Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/navigation-bar/overview

---

## Frame settings
- Name: "Navigation Bar Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Navigation Bar"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · navigation-bar"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/navigation-bar/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To switch between 3–5 top-level destinations of equal importance
  · When users move between tabs often and their contents are independent
  · When you need primary navigation that always shows at the bottom

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Draw one Navigation Bar at full width (360dp)

  ┌─ Navigation Bar (Baseline) ──────────────────────────────┐
  │  Width: 360dp, height: 80dp                              │
  │  Background: Surface (Surface Container)                 │
  │  4 evenly spaced items:                                  │
  │                                                          │
  │  [Home]       [Explore]      [Library]     [Profile]     │
  │  Active:                                                 │
  │    indicator: 64×32dp, Secondary Container, corner 16dp  │
  │    icon: 24dp, On-Surface                                │
  │    label: "Home" (12sp, On-Surface, bold)                │
  │  Inactive:                                               │
  │    icon: 24dp, On-Surface-Variant                        │
  │    label: "Explore" (12sp, On-Surface-Variant)           │
  └──────────────────────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the whole Navigation Bar large and connect numbered labels:
  1. Container — full width, height 80dp, Surface Container background
  2. Active indicator — 64×32dp, Secondary Container, corner 16dp
  3. Icon — 24dp (active: On-Secondary-Container, inactive: On-Surface-Variant)
  4. Label — 12sp (active: On-Surface, inactive: On-Surface-Variant)
  5. Badge (optional) — at the icon's top right

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property                | Value                | Token                            |
  |-------------------------|----------------------|----------------------------------|
  | Height                  | 80 dp                | —                                |
  | Active indicator size   | 64 × 32 dp           | —                                |
  | Active indicator corner | 16 dp                | —                                |
  | Icon size               | 24 dp                | AppIconSize.md                   |
  | Label TextStyle         | labelMedium          | textTheme.labelMedium            |
  | Item count              | 3–5                  | —                                |
  | Container bg            | surfaceContainer     | colorScheme.surfaceContainer     |
  | Active indicator bg     | secondaryContainer   | colorScheme.secondaryContainer   |
  | Active icon color       | onSecondaryContainer | colorScheme.onSecondaryContainer |
  | Inactive icon color     | onSurfaceVariant     | colorScheme.onSurfaceVariant     |
  | Active label color      | onSurface            | colorScheme.onSurface            |
  | Inactive label color    | onSurfaceVariant     | colorScheme.onSurfaceVariant     |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ───────────┐
  │  NavigationBar at the bottom │
  │  → NavigationBar             │
  └──────────────────────────────┘

  ┌─ Tablet / medium ────────────┐
  │  Replace with NavigationRail │
  │  → NavigationRail            │
  └──────────────────────────────┘

  ┌─ Desktop / expanded ───────────┐
  │  Replace with NavigationDrawer │
  │  → NavigationDrawer            │
  └────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Navigation Bar Guide" frame and register each one as a reusable component
- Place 3 components side by side, gap 24px:

  NavigationBar/3Items — 3 items:
  · Component name: "NavigationBar/3Items"
  · Height: 80dp, width: 360dp
  · Background: Surface Container
  · Active indicator: Secondary Container, 64×32dp, corner 16dp
  · Icon: 24dp (selected: On-Secondary-Container / unselected: On-Surface-Variant)
  · Label: 12sp (selected: On-Secondary-Container / unselected: On-Surface-Variant)

  NavigationBar/4Items — 4 items:
  · Component name: "NavigationBar/4Items"
  · Same structure, 4 evenly spaced items

  NavigationBar/5Items — 5 items:
  · Component name: "NavigationBar/5Items"
  · Same structure, 5 evenly spaced items


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  NavigationBar(
    selectedIndex: _selectedIndex,
    onDestinationSelected: (index) => setState(() => _selectedIndex = index),
    destinations: const [
      NavigationDestination(
        icon: Icon(Icons.home_outlined),
        selectedIcon: Icon(Icons.home),  // shown when selected
        label: 'Home',
      ),
      NavigationDestination(
        icon: Icon(Icons.explore_outlined),
        selectedIcon: Icon(Icons.explore),
        label: 'Explore',
      ),
      NavigationDestination(
        icon: Icon(Icons.library_music_outlined),
        selectedIcon: Icon(Icons.library_music),
        label: 'Library',
      ),
    ],
  )

---

## Flutter Usage

> With `AppTheme` applied, `NavigationBar` takes its colors from `colorScheme`.
> Set `backgroundColor` or `indicatorColor` yourself only to **customize**.

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

// Basic — colors come from the theme
NavigationBar(
  selectedIndex: _selectedIndex,
  onDestinationSelected: (index) => setState(() => _selectedIndex = index),
  destinations: [
    NavigationDestination(
      icon: Icon(Icons.home_outlined, size: AppIconSize.md),
      selectedIcon: Icon(Icons.home, size: AppIconSize.md),
      label: 'Home',
    ),
  ],
)

// Customized — when you must set the colors yourself
final cs = Theme.of(context).colorScheme;

NavigationBar(
  selectedIndex: _selectedIndex,
  backgroundColor: cs.surfaceContainer,
  indicatorColor: cs.secondaryContainer,
  onDestinationSelected: (index) {
    setState(() => _selectedIndex = index);
  },
  destinations: [
    NavigationDestination(
      icon: Icon(Icons.home_outlined, size: AppIconSize.md),
      selectedIcon: Icon(Icons.home, size: AppIconSize.md),
      label: 'Home',
    ),
    NavigationDestination(
      icon: Icon(Icons.explore_outlined, size: AppIconSize.md),
      selectedIcon: Icon(Icons.explore, size: AppIconSize.md),
      label: 'Explore',
    ),
    NavigationDestination(
      icon: Icon(Icons.library_music_outlined, size: AppIconSize.md),
      selectedIcon: Icon(Icons.library_music, size: AppIconSize.md),
      label: 'Library',
    ),
  ],
)
```
