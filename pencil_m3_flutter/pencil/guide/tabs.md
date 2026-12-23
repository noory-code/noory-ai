# Tabs

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/tabs/overview |
| Guidelines | https://m3.material.io/components/tabs/guidelines |
| Specs | https://m3.material.io/components/tabs/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Tab bar | `TabBar` |
| Tab content | `TabBarView` |
| Controller | `TabController` / `DefaultTabController` |

## When to use it

- To split related content of the same level into sections
- To move sideways between content, such as news categories, product tabs or profile sections
- To divide content into 5 tabs or fewer and cut down on scrolling
- As secondary navigation below the app bar or within a screen

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Fixed tabs (fitted to the screen width); scrollable if there are many |
| Tablet (medium) | Fixed tabs with roomier widths |
| Desktop/Web (expanded) | Fixed tabs with a max width; can be combined with NavigationRail |

## Variants

- **Primary tabs** — top of the screen, below the AppBar; divide the main content
- **Secondary tabs** — within a screen; divide secondary content
- **Scrollable** — scrolls horizontally when there are many tabs
- **Icon-only** — icons only (46dp high)
- **Icon + Label** — icon above, text below (72dp high)

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Tabs Guide" frame in Pencil.

Draw everything inside this single "Tabs Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)
Reference: https://m3.material.io/components/tabs/overview

---

## Frame settings
- Name: "Tabs Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Tabs"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · tabs"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/tabs/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To split related content of the same level into sections
  · To move sideways between content, such as news categories or product tabs
  · To divide content into 5 tabs or fewer and cut down on scrolling

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Stack 5 variants vertically (width 360dp), gap 24px

  ┌─ Primary / Text-only (width 360dp) ─────────────┐
  │  height: 48dp                                   │
  │  Background: Surface, bottom outlineVariant 1dp │
  │  3 evenly spaced tabs                           │
  │  active: indicator bar 3dp bottom, Primary      │
  │  active label: Primary, titleSmall              │
  │  inactive label: On-Surface-Variant, titleSmall │
  └─────────────────────────────────────────────────┘

  ┌─ Secondary / Text-only (width 360dp) ────────────────────┐
  │  height: 48dp                                            │
  │  active indicator: bottom 2dp bar, On-Surface            │
  │  active label: On-Surface / inactive: On-Surface-Variant │
  └──────────────────────────────────────────────────────────┘

  ┌─ Scrollable (width 360dp, tabs overflow) ─────────────┐
  │  6 tabs, wider than the screen → scrolls horizontally │
  │  First tab selected, right side fades out             │
  └───────────────────────────────────────────────────────┘

  ┌─ Icon-only (width 360dp) ────────────────────────────┐
  │  height: 46dp                                        │
  │  24dp icons, no tab labels                           │
  │  active icon: Primary / inactive: On-Surface-Variant │
  └──────────────────────────────────────────────────────┘

  ┌─ Icon + Label (width 360dp) ───────────────────────┐
  │  height: 72dp                                      │
  │  Icon (24dp) above, text below                     │
  │  active: Primary / inactive: On-Surface-Variant    │
  └────────────────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Primary TabBar (Icon + Label) large and connect numbered labels:
  1. Container — surface background, bottom outlineVariant 1dp
  2. Active indicator — 3dp bar (Primary) / 2dp (Secondary), bottom
  3. Icon (optional) — 24dp, at the top of the tab. Vertically centered when there is no text
  4. Label — titleSmall, below the icon (iconMargin 2dp by default)
  5. State layer — hover/focus/pressed overlay

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property                    | Primary          | Secondary        | Token                            |
  |-----------------------------|------------------|------------------|----------------------------------|
  | Height (text-only)          | 48 dp            | 48 dp            | —                                |
  | Height (icon + text)        | 72 dp            | 72 dp            | —                                |
  | Height (icon-only)          | 46 dp            | 46 dp            | —                                |
  | Indicator height            | 3 dp             | 2 dp             | —                                |
  | Min item width              | 90 dp            | 90 dp            | —                                |
  | Icon size                   | 24 dp            | 24 dp            | —                                |
  | Label TextStyle             | titleSmall       | titleSmall       | textTheme.titleSmall             |
  | Active label / icon color   | primary          | onSurface        | colorScheme.primary / .onSurface |
  | Inactive label / icon color | onSurfaceVariant | onSurfaceVariant | colorScheme.onSurfaceVariant     |
  | Indicator color             | primary          | onSurface        | colorScheme.primary / .onSurface |
  | Container bg                | surface          | surface          | colorScheme.surface              |
  | Divider color               | outlineVariant   | outlineVariant   | colorScheme.outlineVariant       |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────────┐
  │  Fixed tabs, scrollable if many │
  │  → TabBar                       │
  └─────────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Fixed tabs, roomier widths │
  │  → TabBar                   │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────────┐
  │  Fixed tabs with NavigationRail │
  │  → TabBar                       │
  └─────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Tabs Guide" frame and register each one as a reusable component
- Stack 3 components vertically, gap 24px:

  Tabs/Primary/TextOnly — Primary TabBar with text tabs:
  · Component name: "Tabs/Primary/TextOnly"
  · Height: 48dp, width: 360dp, background: Surface
  · Indicator: Primary, 3dp high, bottom
  · Selected label: Primary, titleSmall
  · Unselected label: On-Surface-Variant, titleSmall
  · 3 tabs (Home / Explore / Library)

  Tabs/Secondary/TextOnly — Secondary TabBar with text tabs:
  · Component name: "Tabs/Secondary/TextOnly"
  · Height: 48dp, width: 360dp, background: Surface
  · Indicator: On-Surface, 2dp high, bottom
  · Selected label: On-Surface / unselected: On-Surface-Variant
  · 3 tabs (All / Latest / Popular)

  Tabs/Primary/IconLabel — Primary TabBar with icon+text tabs:
  · Component name: "Tabs/Primary/IconLabel"
  · Height: 72dp, width: 360dp, background: Surface
  · 24dp icon (above) + text (below), gap 2dp
  · Indicator: Primary, 3dp high, bottom
  · 3 tabs (home / explore / library icon + text)

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  // Primary — text-only (48dp)
  DefaultTabController(
    length: 3,
    child: Scaffold(
      appBar: AppBar(
        bottom: TabBar(tabs: [
          Tab(text: 'Home'),
          Tab(text: 'Explore'),
          Tab(text: 'Library'),
        ]),
      ),
      body: TabBarView(children: [...]),
    ),
  )

  // Secondary — secondary tabs within a screen
  TabBar.secondary(tabs: [Tab(text: 'All'), Tab(text: 'Latest')])

  // Icon-only (46dp)
  TabBar(tabs: [
    Tab(icon: Icon(Icons.home_outlined)),
    Tab(icon: Icon(Icons.explore_outlined)),
  ])

  // Icon + Label (72dp)
  TabBar(tabs: [
    Tab(icon: Icon(Icons.home_outlined), text: 'Home'),
    Tab(icon: Icon(Icons.explore_outlined), text: 'Explore'),
  ])

  // Scrollable
  TabBar(
    isScrollable: true,
    tabAlignment: TabAlignment.start,
    tabs: [...],
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// [Tab parameters]
// text       — text label (height: 48dp)
// icon       — icon widget (icon-only: 46dp, icon+text: 72dp)
// iconMargin — space between icon and text (default: bottom 2dp)
// height     — sets the tab height (overrides the automatic icon/text height)
// child      — custom widget (instead of text/icon)

// Primary Tabs — below the AppBar (default, colors come from the theme)
DefaultTabController(
  length: 3,
  child: Scaffold(
    appBar: AppBar(
      bottom: TabBar(
        tabs: const [
          Tab(text: 'Home'),
          Tab(text: 'Explore'),
          Tab(text: 'Library'),
        ],
      ),
    ),
    body: const TabBarView(
      children: [HomeView(), ExploreView(), LibraryView()],
    ),
  ),
)

// Secondary Tabs — secondary tabs within a screen
TabBar.secondary(
  controller: _tabController,
  tabs: const [
    Tab(text: 'All'),
    Tab(text: 'Latest'),
    Tab(text: 'Popular'),
  ],
)

// Scrollable Tabs — scrolls horizontally when there are many tabs
TabBar(
  isScrollable: true,
  tabAlignment: TabAlignment.start, // left-aligned
  tabs: const [
    Tab(text: 'All'),
    Tab(text: 'Music'),
    Tab(text: 'Videos'),
    Tab(text: 'Podcasts'),
    Tab(text: 'Radio'),
  ],
)

// Icon-only Tabs — 46dp (automatic when there is an icon and no text)
TabBar(
  tabs: const [
    Tab(icon: Icon(Icons.home_outlined)),     // 24dp
    Tab(icon: Icon(Icons.explore_outlined)),
    Tab(icon: Icon(Icons.library_music_outlined)),
  ],
)

// Icon + Label Tabs — icon above, text below, 72dp
TabBar(
  tabs: const [
    Tab(icon: Icon(Icons.home_outlined), text: 'Home'),
    Tab(icon: Icon(Icons.explore_outlined), text: 'Explore'),
    Tab(icon: Icon(Icons.library_music_outlined), text: 'Library'),
  ],
)

// Icon + Label — adjust the spacing with iconMargin
TabBar(
  tabs: [
    Tab(
      icon: const Icon(Icons.home_outlined),
      iconMargin: const EdgeInsets.only(bottom: 2.0), // default 2dp
      text: 'Home',
    ),
  ],
)

// Explicit tokens (when you must override the theme)
TabBar(
  labelColor: cs.primary,
  unselectedLabelColor: cs.onSurfaceVariant,
  indicatorColor: cs.primary,
  dividerColor: cs.outlineVariant,
  labelStyle: Theme.of(context).textTheme.titleSmall,
  tabs: const [Tab(text: 'Home'), Tab(text: 'Explore')],
)
```
