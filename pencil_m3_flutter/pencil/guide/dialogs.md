# Dialogs

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/dialogs/overview |
| Guidelines | https://m3.material.io/components/dialogs/guidelines |
| Specs | https://m3.material.io/components/dialogs/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Basic dialog | `AlertDialog` |
| Full-screen dialog | `Dialog.fullscreen()` |
| Custom dialog | `Dialog` + `showDialog()` |

## When to use it

- To confirm a high-risk action that cannot be undone, such as deleting or paying
- To show important information the user must acknowledge
- For a simple form or input focused on one task
- To interrupt the current flow briefly and ask for a decision

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full-screen Dialog (complex forms), Basic Dialog (confirmation) |
| Tablet (medium) | Basic Dialog, max width 560dp |
| Desktop/Web (expanded) | Basic Dialog, centered, max width 560dp |

> Full-screen Dialog is for mobile only. Use a regular Dialog on tablet and desktop.

## Variants

- **Basic** — title + content + buttons (AlertDialog)
- **Full-screen** — the whole screen, for complex tasks (mobile only)

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Dialogs Guide" frame in Pencil.
Draw everything inside this single "Dialogs Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/dialogs/overview

---

## Frame settings
- Name: "Dialogs Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Dialogs"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · dialogs"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/dialogs/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To confirm a high-risk action that cannot be undone, such as deleting or paying
  · To show important information the user must acknowledge
  · To interrupt the current flow briefly and ask for a decision

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 2 variants side by side, gap 24px

  ┌─ Basic Dialog ────────────────────────────┐
  │  Width: 312dp (max 560dp)                 │
  │  Background: surfaceContainerHigh         │
  │  corner: 28dp                             │
  │  Top icon (optional): 24dp, center        │
  │    Normal: secondary / destructive: error │
  │  Title: "Delete item?"                    │
  │    (headlineSmall, onSurface)             │
  │  Body: "This action cannot..."            │
  │    (bodyMedium, onSurfaceVariant)         │
  │  scrim: black 32%                         │
  │  2 buttons at the bottom (right-aligned): │
  │    Cancel (TextButton)                    │
  │    Delete (FilledButton)                  │
  └───────────────────────────────────────────┘

  ┌─ Full-screen Dialog ───────────────────┐
  │  Width: 360dp (full), height: 800dp    │
  │  Background: Surface                   │
  │  Top app bar: Close (X) + title + Save │
  │  Scrollable content area               │
  │  Label: "Full-screen (mobile only)"    │
  └────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Basic Dialog large and connect numbered labels:
  1. Scrim — black 32% (barrierColor)
  2. Container — corner 28dp, surfaceContainerHigh
  3. Icon (optional) — 24dp, center (secondary or error)
  4. Headline — headlineSmall, onSurface, center
  5. Supporting text — bodyMedium, onSurfaceVariant
  6. Action buttons — right-aligned, TextButton + FilledButton

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property                 | Value                | Token                            |
  |--------------------------|----------------------|----------------------------------|
  | Min width                | 280 dp               | —                                |
  | Max width                | 560 dp               | —                                |
  | Corner radius            | 28 dp                | AppRadius.xl                     |
  | Padding (all sides)      | 24 dp                | AppSpacing.x2l                   |
  | Icon size                | 24 dp                | AppIconSize.md                   |
  | Headline TextStyle       | headlineSmall        | textTheme.headlineSmall          |
  | Body TextStyle           | bodyMedium           | textTheme.bodyMedium             |
  | Headline color           | onSurface            | colorScheme.onSurface            |
  | Body color               | onSurfaceVariant     | colorScheme.onSurfaceVariant     |
  | Container color          | surfaceContainerHigh | colorScheme.surfaceContainerHigh |
  | Icon color (normal)      | secondary            | colorScheme.secondary            |
  | Icon color (destructive) | error                | colorScheme.error                |
  | Scrim                    | black 32%            | Colors.black54                   |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ─────────────────┐
  │  Basic or Full-screen              │
  │  → AlertDialog / Dialog.fullscreen │
  └────────────────────────────────────┘

  ┌─ Tablet / medium ───────────┐
  │  Basic Dialog, max 560dp    │
  │  → AlertDialog              │
  └─────────────────────────────┘

  ┌─ Desktop / expanded ────────┐
  │  Basic Dialog, centered     │
  │  → AlertDialog              │
  └─────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Dialogs Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  Dialogs/Basic — basic dialog:
  · Component name: "Dialogs/Basic"
  · Width: 280~560dp, background: Surface Container High, corner: 28dp
  · Icon area: 24dp icon, horizontally centered (optional)
  · Title: 24sp, On-Surface, padding: 24dp
  · Content: 14sp, On-Surface-Variant
  · Button area: right-aligned at the bottom, TextButton + FilledButton

  Dialogs/Basic/WithIcon — dialog with an icon:
  · Component name: "Dialogs/Basic/WithIcon"
  · Width: 280~560dp, background: Surface Container High, corner: 28dp
  · Icon: 24dp, horizontally centered, Secondary or Error color
  · Title: 24sp, On-Surface, centered
  · Content: 14sp, On-Surface-Variant
  · Button area: right-aligned at the bottom, TextButton + FilledButton

  Dialogs/FullScreen — full screen:
  · Component name: "Dialogs/FullScreen"
  · Full-screen layout (mobile only)
  · Top app bar: Close (X) + title + Save button

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Basic Dialog
  showDialog(
    context: context,
    builder: (context) => AlertDialog(
      backgroundColor: cs.surfaceContainerHigh,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(28),
      ),
      icon: Icon(Icons.warning_amber_rounded, color: cs.error),
      title: Text('Delete item?', style: tt.headlineSmall),
      content: Text(
        'This action cannot be undone.',
        style: tt.bodyMedium?.copyWith(color: cs.onSurfaceVariant),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: Text('Cancel')),
        FilledButton(onPressed: () {}, child: Text('Delete')),
      ],
    ),
  );

  // Full-screen Dialog (mobile only)
  Navigator.push(context, MaterialPageRoute(
    fullscreenDialog: true,
    builder: (context) => Scaffold(
      appBar: AppBar(
        leading: IconButton(icon: Icon(Icons.close), onPressed: () => Navigator.pop(context)),
        title: Text('New item'),
        actions: [TextButton(onPressed: () {}, child: Text('Save'))],
      ),
      body: Placeholder(),
    ),
  ));

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;
final tt = Theme.of(context).textTheme;

// Basic Dialog — confirm/cancel
showDialog(
  context: context,
  builder: (context) => AlertDialog(
    backgroundColor: cs.surfaceContainerHigh,
    elevation: AppElevation.level3, // 6dp
    shape: RoundedRectangleBorder(
      borderRadius: BorderRadius.circular(AppRadius.xl), // 28dp
    ),
    icon: Icon(Icons.warning_amber_rounded, color: cs.error),
    title: Text('Delete this item?', style: tt.headlineSmall),
    contentPadding: EdgeInsets.fromLTRB(
      AppSpacing.x2l, AppSpacing.sm, AppSpacing.x2l, AppSpacing.x2l,
    ),
    content: Text(
      'This action cannot be undone.',
      style: tt.bodyMedium?.copyWith(color: cs.onSurfaceVariant),
    ),
    actionsPadding: EdgeInsets.symmetric(
      horizontal: AppSpacing.x2l, vertical: AppSpacing.sm,
    ),
    actions: [
      TextButton(
        onPressed: () => Navigator.pop(context),
        child: const Text('Cancel'),
      ),
      FilledButton(
        onPressed: () => Navigator.pop(context, true),
        child: const Text('Delete'),
      ),
    ],
  ),
);

// barrierDismissible — false for high-risk actions (a tap outside does not close it)
showDialog(
  context: context,
  barrierDismissible: false,
  builder: (context) => AlertDialog(
    title: const Text('Proceed with payment?'),
    content: const Text('You will be charged immediately.'),
    actions: [
      TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancel')),
      FilledButton(onPressed: () => Navigator.pop(context, true), child: const Text('Pay')),
    ],
  ),
);

// scrollable — for long content (terms of service, etc.)
AlertDialog(
  scrollable: true,
  title: const Text('Terms of service'),
  content: const Text('...long content...'),
  actions: [
    TextButton(onPressed: () => Navigator.pop(context), child: const Text('Close')),
  ],
)

// actionsAlignment — changes the button alignment (default: MainAxisAlignment.end)
AlertDialog(
  actionsAlignment: MainAxisAlignment.spaceEvenly,
  actions: [
    TextButton(onPressed: () => Navigator.pop(context), child: const Text('Later')),
    FilledButton(onPressed: () {}, child: const Text('Update')),
  ],
)

// Full-screen Dialog — complex forms (mobile only)
// Option 1: Navigator.push + fullscreenDialog: true (recommended)
Navigator.push(
  context,
  MaterialPageRoute(
    fullscreenDialog: true,
    builder: (context) => Scaffold(
      appBar: AppBar(
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: () => Navigator.pop(context),
        ),
        title: const Text('Create new item'),
        actions: [
          TextButton(onPressed: () {}, child: const Text('Save')),
        ],
      ),
      body: const Placeholder(),
    ),
  ),
);

// Option 2: the Dialog.fullscreen() constructor (Flutter 3.10+)
showDialog(
  context: context,
  builder: (context) => Dialog.fullscreen(
    child: Scaffold(
      appBar: AppBar(
        leading: IconButton(
          icon: const Icon(Icons.close),
          onPressed: () => Navigator.pop(context),
        ),
        title: const Text('Create new item'),
        actions: [
          TextButton(onPressed: () {}, child: const Text('Save')),
        ],
      ),
      body: const Placeholder(),
    ),
  ),
);
```
