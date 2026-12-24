# Top App Bar

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/app-bars/overview |
| Guidelines | https://m3.material.io/components/app-bars/guidelines |
| Specs | https://m3.material.io/components/app-bars/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Small | `AppBar` |
| Center-aligned | `AppBar(centerTitle: true)` |
| Medium | `SliverAppBar.medium()` |
| Large | `SliverAppBar.large()` |
| Collapsing (custom) | `SliverAppBar(pinned/floating/snap)` |

## When to use it

- To put the screen title, Back and main actions (search, more) at the top
- When the app bar should shrink or disappear on scroll (collapsing)
- To move through the hierarchy with a navigation drawer or Back
- Medium/Large suit detail screens that need room for a title

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Small or Center-aligned AppBar, Medium/Large (content details) |
| Tablet (medium) | Small AppBar, room for more action icons |
| Desktop/Web (expanded) | Small AppBar or custom header; spread actions over a toolbar or sidebar |

## Variants

- **Small** — standard, 1-line title
- **Center-aligned** — centered title (social/media apps)
- **Medium** — 2-line title that shrinks on scroll
- **Large** — large title that shrinks on scroll

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Top App Bar Guide" frame in Pencil.

Draw everything inside this single "Top App Bar Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)
Reference: https://m3.material.io/components/app-bars/overview

---

## Frame settings
- Name: "Top App Bar Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Top App Bar"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · app-bars"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/app-bars/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To put the screen title, Back and main actions (search, more) at the top
  · When the app bar should shrink or disappear on scroll (collapsing)
  · Medium/Large suit detail screens that need room for a title

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Stack 4 variants vertically (width 360dp), gap 16px

  ┌─ Small (width 360dp, height 64dp) ───────────────────────┐
  │  Background: Surface Container                           │
  │  Left: Back icon (24dp, On-Surface-Variant)              │
  │  Title: "Page title" (titleLarge 22sp, On-Surface, left) │
  │  Right: 2 action icons (24dp)                            │
  └──────────────────────────────────────────────────────────┘

  ┌─ Center-aligned (width 360dp, height 64dp) ──────────┐
  │  Left: Back icon                                     │
  │  Title: "Page title" (titleLarge 22sp, centered)     │
  │  Right: action icon                                  │
  └──────────────────────────────────────────────────────┘

  ┌─ Medium (width 360dp, expanded 112dp / collapsed 64dp) ──┐
  │  Top row: Back + icons on the right                      │
  │  Bottom: "Page title" (headlineSmall, left bottom)       │
  └──────────────────────────────────────────────────────────┘

  ┌─ Large (width 360dp, expanded 152dp / collapsed 64dp) ──┐
  │  Top row: Back + icons on the right                     │
  │  Bottom: "Page title" (headlineMedium, left bottom)     │
  └─────────────────────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Small AppBar large and connect numbered labels:
  1. Container — surfaceContainer background, full width
  2. Leading icon — Back/menu 24dp, onSurfaceVariant
  3. Title — titleLarge (Small/Center, collapsed) / headlineSmall (Medium expanded) / headlineMedium (Large expanded), onSurface
  4. Trailing icons — actions on the right 24dp, onSurfaceVariant (max 3 recommended)
  5. Scroll elevation — turns surfaceContainerHigh on scroll (scrolledUnderElevation)
  6. Bottom slot (optional) — can hold a TabBar (AppBar.bottom)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property                    | Small / Center       | Medium                            | Large                             | Token                            |
  |-----------------------------|----------------------|-----------------------------------|-----------------------------------|----------------------------------|
  | Height                      | 64 dp                | expanded 112 dp / collapsed 64 dp | expanded 152 dp / collapsed 64 dp | —                                |
  | Title TextStyle (collapsed) | titleLarge           | titleLarge                        | titleLarge                        | textTheme.titleLarge             |
  | Title TextStyle (expanded)  | —                    | headlineSmall                     | headlineMedium                    | textTheme.headlineSmall/Medium   |
  | Title align                 | Start / Center       | Start (bottom)                    | Start (bottom)                    | centerTitle: true/false          |
  | Icon size                   | 24 dp                | 24 dp                             | 24 dp                             | —                                |
  | Container bg                | surfaceContainer     | surfaceContainer                  | surfaceContainer                  | colorScheme.surfaceContainer     |
  | Title color                 | onSurface            | onSurface                         | onSurface                         | colorScheme.onSurface            |
  | Icon color                  | onSurfaceVariant     | onSurfaceVariant                  | onSurfaceVariant                  | colorScheme.onSurfaceVariant     |
  | Scrolled-under bg           | surfaceContainerHigh | surfaceContainerHigh              | surfaceContainerHigh              | colorScheme.surfaceContainerHigh |
  | scrolledUnderElevation      | 3 (default)          | 3 (default)                       | 3 (default)                       | — (0 = shadow none)              |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Small or Center-aligned    │
  │  → AppBar                   │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Small, more action icons   │
  │  → AppBar                   │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Small or custom header     │
  │  → AppBar                   │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Top App Bar Guide" frame and register each one as a reusable component
- Place 4 components side by side, gap 24px:

  TopAppBar/Small — standard 1-line app bar:
  · Component name: "TopAppBar/Small"
  · Height: 64dp, width: 360dp, background: Surface Container
  · Leading: Back icon 24dp, On-Surface-Variant
  · Title: titleLarge 22sp, On-Surface, left-aligned
  · Actions: 2 icons on the right 24dp, On-Surface-Variant

  TopAppBar/CenterAligned — centered app bar:
  · Component name: "TopAppBar/CenterAligned"
  · Height: 64dp, same structure
  · Title: titleLarge 22sp, On-Surface, centered

  TopAppBar/Medium — 2-line collapsing app bar (expanded):
  · Component name: "TopAppBar/Medium"
  · Height: 112dp (expanded) / 64dp (collapsed), background: Surface Container
  · Top: Back + icons on the right (24dp)
  · Bottom: title headlineSmall, On-Surface, left bottom

  TopAppBar/Large — large-title collapsing app bar (expanded):
  · Component name: "TopAppBar/Large"
  · Height: 152dp (expanded) / 64dp (collapsed), background: Surface Container
  · Top: Back + icons on the right
  · Bottom: title headlineMedium, On-Surface, left bottom

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  // Small
  AppBar(
    leading: IconButton(icon: Icon(Icons.arrow_back), onPressed: () {}),
    title: Text('Page title'),
    actions: [IconButton(icon: Icon(Icons.search), onPressed: () {})],
  )

  // Medium (collapsing)
  CustomScrollView(slivers: [
    SliverAppBar.medium(
      title: Text('Page title'),
      leading: IconButton(icon: Icon(Icons.arrow_back), onPressed: () {}),
    ),
    SliverFillRemaining(child: content),
  ])

  // Large (collapsing)
  CustomScrollView(slivers: [
    SliverAppBar.large(title: Text('Page title')),
    SliverFillRemaining(child: content),
  ])

---

## Flutter Usage

> With `AppTheme` applied, `AppBar` takes its colors from `colorScheme`.
> Set `backgroundColor` or `foregroundColor` yourself only to **customize**.

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

// Small AppBar — basic (colors come from the theme)
AppBar(
  title: const Text('Page title'),
  leading: IconButton(
    icon: const Icon(Icons.arrow_back),
    onPressed: () => Navigator.of(context).pop(),
  ),
  actions: [
    IconButton(icon: const Icon(Icons.search), onPressed: () {}),
    IconButton(icon: const Icon(Icons.more_vert), onPressed: () {}),
  ],
)

// Center-aligned AppBar
AppBar(
  centerTitle: true,
  title: const Text('Page title'),
  leading: IconButton(
    icon: const Icon(Icons.arrow_back),
    onPressed: () => Navigator.of(context).pop(),
  ),
)

// No leading — root screen or custom leading
AppBar(
  automaticallyImplyLeading: false, // do not add a Back button automatically
  title: const Text('Home'),
  leading: IconButton(
    icon: const Icon(Icons.menu),
    onPressed: () => _scaffoldKey.currentState?.openDrawer(),
  ),
)

// AppBar + TabBar
AppBar(
  title: const Text('Page title'),
  bottom: TabBar(
    controller: _tabController,
    tabs: const [Tab(text: 'All'), Tab(text: 'Latest')],
  ),
)

// scrolledUnderElevation — suppress elevation on scroll
AppBar(
  title: const Text('Page title'),
  scrolledUnderElevation: 0, // 0 = no shadow/color change on scroll
)

// toolbarHeight — 64dp in the M3 spec / 56dp by default in Flutter (kToolbarHeight)
// To follow M3, set it to 64 explicitly
AppBar(
  toolbarHeight: 64,
  title: const Text('Page title'),
)

// Medium (collapsing) — the title shrinks on scroll
CustomScrollView(
  slivers: [
    SliverAppBar.medium(
      title: const Text('Page title'),
      leading: IconButton(
        icon: const Icon(Icons.arrow_back),
        onPressed: () => Navigator.of(context).pop(),
      ),
      actions: [
        IconButton(icon: const Icon(Icons.more_vert), onPressed: () {}),
      ],
    ),
    SliverList(delegate: SliverChildListDelegate([...])),
  ],
)

// Large (collapsing) — large title, detail screens
CustomScrollView(
  slivers: [
    SliverAppBar.large(
      title: const Text('Details'),
      leading: IconButton(
        icon: const Icon(Icons.arrow_back),
        onPressed: () => Navigator.of(context).pop(),
      ),
      actions: [
        IconButton(icon: const Icon(Icons.share), onPressed: () {}),
      ],
    ),
    SliverFillRemaining(child: content),
  ],
)

// SliverAppBar — custom mix of pinned/floating/snap
// pinned: true  → the app bar stays in place on scroll (always visible)
// floating: true → appears as soon as you scroll back
// snap: true    → with floating; opens fully once part of it shows (needs floating)
SliverAppBar(
  pinned: true,
  floating: false,
  snap: false,
  expandedHeight: 152,
  flexibleSpace: FlexibleSpaceBar(
    title: const Text('Page title'),
    background: Image.network(imageUrl, fit: BoxFit.cover), // background image
  ),
)
```
