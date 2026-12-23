# Search

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/search/overview |
| Guidelines | https://m3.material.io/components/search/guidelines |
| Specs | https://m3.material.io/components/search/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Search bar | `SearchBar` |
| Search with suggestions | `SearchAnchor` |

## When to use it

- To find content in the app quickly by keyword
- When you need autocomplete or recent-search suggestions
- For search in the app bar, or a separate search bar at the top of the screen
- For combined UI that offers filtering and search together

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full-width SearchBar; a tap opens a full-screen SearchView |
| Tablet (medium) | Fixed-width SearchBar (max 720dp), dropdown SearchView |
| Desktop/Web (expanded) | SearchBar fixed at the top center, dropdown result list |

## Variants

- **Search bar** — search input field that is always visible
- **Search view** — expands to full screen or a dropdown while searching

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Search Guide" frame in Pencil.
Draw everything inside this single "Search Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/search/overview

---

## Frame settings
- Name: "Search Guide"
- Background: Surface color (see the Color Scheme)
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Search"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · search"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/search/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To find content in the app quickly by keyword
  · When you need autocomplete or recent-search suggestions
  · For combined UI that offers filtering and search together

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Stack 2 variants vertically, gap 24px

  ┌─ Search Bar (width 360dp) ──────────────┐
  │  height: 56dp                           │
  │  Background: Search Container (Surface) │
  │  corner: 28dp (full pill)               │
  │  leading: search icon (24dp)            │
  │  placeholder: "Search..." (16sp)        │
  │  trailing: avatar/mic icon              │
  │  shadow: elevation 1                    │
  └─────────────────────────────────────────┘

  ┌─ Search View (width 360dp, h 500dp) ──┐
  │  SearchBar at the top (fixed)         │
  │  Below: results / suggestions         │
  │  Background: Surface                  │
  │  Result items: ListTile format        │
  │  Divider: Outline Variant             │
  └───────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Search Bar large and connect numbered labels:
  1. Container — pill shape, corner 28dp, surfaceContainerHigh background
  2. Leading icon — search icon 24dp, onSurfaceVariant
  3. Placeholder / Input — bodyLarge, onSurfaceVariant / onSurface
  4. Trailing element — avatar, mic, clear icon (onSurfaceVariant)
  5. Shadow — elevation Level 1

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property        | Value                | Token                            |
  |-----------------|----------------------|----------------------------------|
  | Height          | 56 dp                | —                                |
  | Corner radius   | 28 dp (pill)         | —                                |
  | Leading icon    | 24 dp                | AppIconSize.md                   |
  | Input TextStyle | bodyLarge            | textTheme.bodyLarge              |
  | Elevation       | Level 1              | AppElevation.level1              |
  | Container bg    | surfaceContainerHigh | colorScheme.surfaceContainerHigh |
  | Icon color      | onSurfaceVariant     | colorScheme.onSurfaceVariant     |
  | Text color      | onSurface            | colorScheme.onSurface            |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────────┐
  │  Full width, full screen on tap │
  │  → SearchBar + SearchAnchor     │
  └─────────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Fixed width (max 720dp)    │
  │  → SearchBar + SearchAnchor │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Fixed top center, dropdown │
  │  → SearchBar + SearchAnchor │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Search Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  Search/Bar — fixed at the top:
  · Component name: "Search/Bar"
  · Height: 56dp, width: 360dp, corner: 28dp (pill)
  · Background: Surface Container High
  · Leading: search icon 24dp, On-Surface-Variant
  · Placeholder: 16sp, On-Surface-Variant
  · Elevation: Level 1

  Search/View — expands to full screen:
  · Component name: "Search/View"
  · Top Bar area: 56dp (same as Bar)
  · Result list: Surface background, ListTile format
  · Divider: Outline Variant


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  SearchAnchor(
    builder: (context, controller) => SearchBar(
      controller: controller,
      hintText: 'Search...',
      leading: Icon(Icons.search),
      onTap: () => controller.openView(),
    ),
    suggestionsBuilder: (context, controller) => [
      ListTile(title: Text('Recent search 1')),
      ListTile(title: Text('Recent search 2')),
    ],
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// SearchBar + SearchAnchor — basic (M3, Flutter 3.10+)
SearchAnchor(
  builder: (context, controller) => SearchBar(
    controller: controller,
    hintText: 'Search',
    leading: const Icon(Icons.search, size: AppIconSize.md),
    padding: const WidgetStatePropertyAll(
      EdgeInsets.symmetric(horizontal: AppSpacing.base),
    ),
    elevation: const WidgetStatePropertyAll(AppElevation.level1),
    onTap: () => controller.openView(),
    onChanged: (_) => controller.openView(),
  ),
  suggestionsBuilder: (context, controller) => [
    ListTile(
      leading: const Icon(Icons.history),
      title: const Text('Recent search 1'),
      onTap: () => controller.closeView('Recent search 1'),
    ),
    ListTile(
      leading: const Icon(Icons.history),
      title: const Text('Recent search 2'),
      onTap: () => controller.closeView('Recent search 2'),
    ),
  ],
)

// trailing — microphone + clear button
SearchBar(
  hintText: 'Search',
  leading: const Icon(Icons.search, size: AppIconSize.md),
  trailing: [
    IconButton(
      icon: const Icon(Icons.mic, size: AppIconSize.md),
      onPressed: () {},
    ),
    if (_query.isNotEmpty)
      IconButton(
        icon: const Icon(Icons.close, size: AppIconSize.md),
        onPressed: () => _controller.clear(),
      ),
  ],
  onChanged: (q) => setState(() => _query = q),
)

// SearchBar on its own (no suggestions)
SearchBar(
  hintText: 'Search',
  leading: const Icon(Icons.search, size: AppIconSize.md),
  onSubmitted: (query) {
    // Run the search
  },
)
```
