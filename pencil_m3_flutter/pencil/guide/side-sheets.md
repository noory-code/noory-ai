# Side Sheets

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/side-sheets/overview |
| Guidelines | https://m3.material.io/components/side-sheets/guidelines |
| Specs | https://m3.material.io/components/side-sheets/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Modal | Custom implementation or a third-party package |
| Persistent | `Scaffold.endDrawer` or a custom layout |

> Flutter has no dedicated Side Sheet widget. Build it with `endDrawer` or a custom `AnimatedContainer`.

## When to use it

- When wide screens (tablet, desktop) need an extra panel next to the main content
- To show filters, settings or details without covering the main content
- On large screens where a Bottom Sheet has too little vertical space
- For side tasks that keep the context, such as form input or a review panel

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | **Do not use** → use a Bottom Sheet |
| Tablet (medium) | A Modal Side Sheet is possible |
| Desktop/Web (expanded) | **Persistent Side Sheet** — fixed next to the main content |

## Variants

- **Modal** — shown above a scrim
- **Persistent** — shown next to the main content

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Side Sheets Guide" frame in Pencil.

Draw everything inside this single "Side Sheets Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)
Reference: https://m3.material.io/components/side-sheets/overview

---

## Frame settings
- Name: "Side Sheets Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Side Sheets"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · side-sheets"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/side-sheets/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · When tablet/desktop screens need an extra panel next to the main content
  · To show filters, settings or details without covering the main content
  · Alternative on large screens where a Bottom Sheet has too little vertical space

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 2 variants side by side, gap 24px

  ┌─ Modal Side Sheet (1024×800dp) ──────┐
  │  Left: main content (680dp)          │
  │  scrim: #000 32%                     │
  │  Right: Side Sheet (344dp)           │
  │    Background: Surface Container Low │
  │    Top corners: 16dp (left side)     │
  │    Header: title + Close X           │
  │    Contents: list of filter options  │
  └──────────────────────────────────────┘

  ┌─ Persistent Side Sheet (1024×800dp) ──┐
  │  Left: main content (680dp)           │
  │  Right: Side Sheet (344dp)            │
  │    Background: Surface Container Low  │
  │    No scrim (always visible)          │
  │    left border: 1dp, Outline          │
  └───────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Modal Side Sheet large and connect numbered labels:
  1. Scrim — translucent overlay over the main content (#000 32%)
  2. Container — surfaceContainerLow background, left corner 16dp
  3. Header — title titleLarge + close icon 24dp (onSurface)
  4. Content area — scrollable
  5. Action area (optional) — button area at the bottom

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property             | Value               | Token                           |
  |----------------------|---------------------|---------------------------------|
  | Width                | 256–400 dp          | —                               |
  | Left corner (modal)  | 16 dp               | AppRadius.md                    |
  | Header height        | 56 dp               | —                               |
  | Header TextStyle     | titleLarge          | textTheme.titleLarge            |
  | Container bg         | surfaceContainerLow | colorScheme.surfaceContainerLow |
  | Header icon color    | onSurface           | colorScheme.onSurface           |
  | Scrim (modal)        | black 32%           | Colors.black54                  |
  | Divider (persistent) | outlineVariant      | colorScheme.outlineVariant      |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Not used                   │
  │  → Use a Bottom Sheet       │
  └─────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Use a Modal Side Sheet     │
  │  → Scaffold.endDrawer       │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Persistent Side Sheet      │
  │  → Custom Row layout        │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Side Sheets Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  SideSheet/Modal — with scrim:
  · Component name: "SideSheet/Modal"
  · Width: 344dp, height: full screen
  · Background: Surface Container Low
  · Top left corner: 16dp
  · Header: 56dp, horizontal padding 24dp, title 24sp On-Surface
  · Scrim: rgba(0,0,0,0.32)

  SideSheet/Persistent — fixed next to the main content:
  · Component name: "SideSheet/Persistent"
  · Width: 344dp, scrim none
  · Background: Surface Container Low
  · Left divider: Outline 1dp


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  // Modal (with endDrawer)
  Scaffold(
    endDrawer: SizedBox(
      width: 344,
      child: Drawer(child: Column(...)),
    ),
  )

  // Persistent (Row layout)
  Row(children: [
    Expanded(child: mainContent),
    SizedBox(width: 344, child: sideSheetContent),
  ])

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;
final tt = Theme.of(context).textTheme;

// Modal Side Sheet — with endDrawer
Scaffold(
  endDrawer: SizedBox(
    width: 344,
    child: Drawer(
      backgroundColor: cs.surfaceContainerLow,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.only(
          topLeft: Radius.circular(AppRadius.md),     // 16dp
          bottomLeft: Radius.circular(AppRadius.md),
        ),
      ),
      child: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: EdgeInsets.symmetric(
                horizontal: AppSpacing.x2l, vertical: AppSpacing.md,
              ),
              child: Row(
                children: [
                  Text('Filters', style: tt.titleLarge),
                  const Spacer(),
                  IconButton(
                    icon: const Icon(Icons.close, size: AppIconSize.md),
                    color: cs.onSurface,
                    onPressed: () => Navigator.pop(context),
                  ),
                ],
              ),
            ),
            const Divider(),
            // List of filter options
            Expanded(child: ListView(children: [/* options */])),
          ],
        ),
      ),
    ),
  ),
)

// Persistent Side Sheet — built with a Row layout
Row(
  children: [
    Expanded(child: mainContent),
    Container(
      width: 344,
      decoration: BoxDecoration(
        color: cs.surfaceContainerLow,
        border: Border(
          left: BorderSide(color: cs.outlineVariant),
        ),
      ),
      child: sideSheetContent,
    ),
  ],
)
```
