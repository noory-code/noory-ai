# Bottom Sheets

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/bottom-sheets/overview |
| Guidelines | https://m3.material.io/components/bottom-sheets/guidelines |
| Specs | https://m3.material.io/components/bottom-sheets/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Modal | `showModalBottomSheet()` |
| Persistent | `ScaffoldState.showBottomSheet()` |
| Base | `BottomSheet` |

## When to use it

- To present choices that need the user's attention as a Modal
- To keep extra information at the bottom without covering the main content
- For supporting flows such as sharing, filters and details
- To offer more options than a menu or dialog can hold

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Use a Bottom Sheet (modal or persistent) |
| Tablet (medium) | Bottom Sheet, or consider a Side Sheet instead |
| Desktop/Web (expanded) | Prefer a Side Sheet or Dialog instead |

> On wide screens a Bottom Sheet is shown narrow and centered, or replaced by a Side Sheet.

## Variants

- **Modal** — blocks touches elsewhere and holds the focus
- **Persistent** — can be used at the same time as the rest of the screen

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Bottom Sheets Guide" frame in Pencil.
Draw everything inside this single "Bottom Sheets Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/bottom-sheets/overview

---

## Frame settings
- Name: "Bottom Sheets Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Bottom Sheets"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · bottom-sheets"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/bottom-sheets/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To present choices that need the user's attention as a Modal
  · To keep extra information at the bottom without covering the main content
  · For supporting flows such as sharing, filters and details

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 2 variants side by side, gap 24px

  ┌─ Modal ────────────────────────────────────┐
  │  Width: 360dp                              │
  │  Background: translucent scrim (#000, 32%) │
  │  Draw the sheet on top (height 320dp):     │
  │    Background: Surface (Surface)           │
  │    Top corners: 28dp                       │
  │    drag handle: 32×4dp bar, centered       │
  │    handle color: Outline Variant           │
  │    Contents: 3 lines of text (options)     │
  │  Label: "Modal"                            │
  └────────────────────────────────────────────┘

  ┌─ Persistent ─────────────────────────┐
  │  Width: 360dp, full height: 640dp    │
  │  Bottom 200dp: sheet area            │
  │  Top 440dp: main content (gray)      │
  │  sheet background: Surface (Surface) │
  │  sheet top corners: 28dp             │
  │  drag handle: 32×4dp bar, centered   │
  │  Label: "Persistent"                 │
  └──────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Modal Bottom Sheet large and connect numbered labels:
  1. Scrim — translucent overlay, #000 32%
  2. Container — surfaceContainerLow background, top corner 28dp
  3. Drag handle — 32×4dp, onSurfaceVariant, top center
  4. Header (optional) — title text (titleMedium, onSurface)
  5. Content area — scrollable

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property           | Value               | Token                           |
  |--------------------|---------------------|---------------------------------|
  | Top corner radius  | 28 dp               | AppRadius.xl                    |
  | Drag handle width  | 32 dp               | —                               |
  | Drag handle height | 4 dp                | —                               |
  | Drag handle color  | onSurfaceVariant    | colorScheme.onSurfaceVariant    |
  | Min height         | not defined         | —                               |
  | Max height         | 90% of the screen   | —                               |
  | Container bg       | surfaceContainerLow | colorScheme.surfaceContainerLow |
  | Header TextStyle   | titleMedium         | textTheme.titleMedium           |
  | Scrim              | black 32%           | Colors.black54                  |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Use a Bottom Sheet         │
  │  → showModalBottomSheet()   │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Bottom or Side Sheet       │
  │  → Consider a Side Sheet    │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ───────────┐
  │  Prefer a Dialog or Side Sheet │
  │  → showDialog()                │
  └────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Bottom Sheets Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  BottomSheet/Modal — with scrim:
  · Component name: "BottomSheet/Modal"
  · Width: 360dp, background: Surface Container Low
  · Top corners: 28dp
  · Drag handle: 32×4dp, On-Surface-Variant, horizontally centered at the top (22dp padding above the handle)
  · Content padding: horizontal 16dp
  · Scrim: rgba(0,0,0,0.32)

  BottomSheet/Persistent — no scrim:
  · Component name: "BottomSheet/Persistent"
  · Width: 360dp, background: Surface Container Low
  · Top corners: 28dp
  · Drag handle: 32×4dp, On-Surface-Variant, horizontally centered at the top


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Modal Bottom Sheet
  showModalBottomSheet(
    context: context,
    builder: (context) => const SizedBox(
      height: 300,
      child: Center(child: Text('Content')),
    ),
  );

  // Persistent Bottom Sheet
  Scaffold.of(context).showBottomSheet(
    (context) => const SizedBox(height: 200),
  );

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;
final tt = Theme.of(context).textTheme;

// Modal Bottom Sheet — basic (colors come from the theme)
showModalBottomSheet(
  context: context,
  backgroundColor: cs.surfaceContainerLow,
  shape: const RoundedRectangleBorder(
    borderRadius: BorderRadius.vertical(
      top: Radius.circular(AppRadius.xl), // 28dp
    ),
  ),
  builder: (context) => Padding(
    padding: EdgeInsets.fromLTRB(
      AppSpacing.lg, AppSpacing.md, AppSpacing.lg, AppSpacing.x2l,
    ),
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Container(
          width: 32,
          height: 4,
          decoration: BoxDecoration(
            color: cs.onSurfaceVariant.withValues(alpha: AppOpacity.pressed),
            borderRadius: BorderRadius.circular(AppRadius.xs),
          ),
        ),
        SizedBox(height: AppSpacing.lg),
        Text('Choose an option', style: tt.titleMedium),
      ],
    ),
  ),
);

// isScrollControlled — expands up to 90% of the screen height (long lists, forms)
showModalBottomSheet(
  context: context,
  isScrollControlled: true,
  useSafeArea: true,  // keeps clear of the home indicator
  builder: (context) => DraggableScrollableSheet(
    expand: false,
    initialChildSize: 0.5,
    minChildSize: 0.25,
    maxChildSize: 0.9,
    builder: (context, scrollController) => ListView.builder(
      controller: scrollController,
      itemCount: 20,
      itemBuilder: (context, index) => ListTile(title: Text('Item $index')),
    ),
  ),
);

// Persistent Bottom Sheet
Scaffold.of(context).showBottomSheet(
  (context) => const SizedBox(height: 200, child: Placeholder()),
);
```
