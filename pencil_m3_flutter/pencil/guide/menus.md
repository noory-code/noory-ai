# Menus

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/menus/overview |
| Guidelines | https://m3.material.io/components/menus/guidelines |
| Specs | https://m3.material.io/components/menus/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Dropdown menu | `DropdownMenu` |
| Popup menu | `PopupMenuButton` |
| Menu anchor | `MenuAnchor` |
| Cascading menu | `SubmenuButton` |

## When to use it

- To open a temporary list of choices from an icon button or text field
- To show secondary actions from a More (⋮) button
- To pick one value from a dropdown
- To show a context menu on long press or right-click

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | PopupMenuButton, max width 80% of the screen |
| Tablet (medium) | Same; keep the touch target size |
| Desktop/Web (expanded) | Right-click Context Menu; Cascading menus are an option |

## Variants

- **Dropdown** — selection menu in the form of a text field
- **Popup** — list that pops up from a button
- **Cascading** — hierarchy with submenus

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Menus Guide" frame in Pencil.
Draw everything inside this single "Menus Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/menus/overview

---

## Frame settings
- Name: "Menus Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Menus"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · menus"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/menus/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To open a temporary list of choices from an icon button
  · To show secondary actions from a More (⋮) button
  · To pick one value from a dropdown

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 3 variants side by side, gap 24px

  ┌─ Dropdown Menu ───────────────────────┐
  │  Text field (width 200dp, h 56dp)     │
  │  "Select option" + dropdown arrow     │
  │  Menu panel below (w 200, h 160dp)    │
  │  bg: Surface, corner 4dp              │
  │  shadow: dp2                          │
  │  3 items (height 48dp each):          │
  │    "Option 1", "Option 2", "Option 3" │
  └───────────────────────────────────────┘

  ┌─ Popup Menu ───────────────────────────────────┐
  │  ⋮ icon button (48×48dp)                       │
  │  Menu panel at the bottom right (w 180, h 160) │
  │  bg: Surface, corner 4dp                       │
  │  shadow: dp2                                   │
  │  3 items (h 48dp each):                        │
  │    "Rename", "Delete", "Share"                 │
  └────────────────────────────────────────────────┘

  ┌─ Cascading Menu ───────────────────┐
  │  Menu panel (w 180dp)              │
  │  Item: "Share ▶"                   │
  │  Submenu panel opens on the right  │
  │    "Email", "Message", "Copy link" │
  └────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Popup Menu large and connect numbered labels:
  1. Menu container — Surface bg, corner 4dp, shadow dp2
  2. Menu item — height 48dp, hpad 12dp
  3. Leading icon (optional) — 24dp
  4. Item label — 14sp, On-Surface
  5. Trailing element (optional) — shortcut or arrow
  6. Divider (optional) — separates groups

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property             | Value            |
  |----------------------|------------------|
  | Item height          | 48 dp            |
  | Min width            | 112 dp           |
  | Max width            | 280 dp           |
  | Horizontal pad       | 12 dp            |
  | Corner radius        | 4 dp             |
  | Elevation            | Level 2          |
  | Label TextStyle (M3) | labelLarge       |
  | Label color          | onSurface        |
  | Leading icon color   | onSurfaceVariant |
  | Trailing text color  | onSurfaceVariant |
  | Container bg         | surfaceContainer |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Use PopupMenuButton        │
  │  → PopupMenuButton          │
  └─────────────────────────────┘

  ┌─ Tablet / medium ─────────────┐
  │  Same; keep touch target size │
  │  → PopupMenuButton            │
  └───────────────────────────────┘

  ┌─ Desktop / expanded ──────────┐
  │  Right-click menu, Cascading  │
  │  → MenuAnchor + SubmenuButton │
  └───────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Menus Guide" frame and register each one as a reusable component
- Place 2 components side by side, gap 24px:

  Menus/DropdownMenu — attached to a text field:
  · Component name: "Menus/DropdownMenu"
  · Width: 112~280dp, background: Surface Container, corner: 4dp
  · Elevation: Level 2
  · Items: height 48dp, horizontal padding 12dp

  Menus/MenuItem — single item:
  · Component name: "Menus/MenuItem"
  · Height: 48dp, horizontal padding: 12dp
  · Text: 14sp, On-Surface
  · leading icon: 24dp, On-Surface-Variant (optional)
  · trailing text: On-Surface-Variant (shortcut, optional)


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Dropdown
  DropdownMenu(
    dropdownMenuEntries: [
      DropdownMenuEntry(value: 1, label: 'Option 1'),
      DropdownMenuEntry(value: 2, label: 'Option 2'),
    ],
    onSelected: (value) {},
  )

  // Popup
  PopupMenuButton(
    itemBuilder: (context) => [
      PopupMenuItem(value: 'rename', child: Text('Rename')),
      PopupMenuItem(value: 'delete', child: Text('Delete')),
    ],
    onSelected: (value) {},
  )

  // Cascading (MenuAnchor + SubmenuButton)
  MenuAnchor(
    menuChildren: [
      MenuItemButton(child: Text('Option 1'), onPressed: () {}),
      SubmenuButton(
        menuChildren: [
          MenuItemButton(child: Text('Sub 1'), onPressed: () {}),
        ],
        child: Text('More ▶'),
      ),
    ],
    builder: (context, controller, child) => IconButton(
      icon: Icon(Icons.more_vert),
      onPressed: () => controller.isOpen ? controller.close() : controller.open(),
    ),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;
final tt = Theme.of(context).textTheme;

// Dropdown Menu
DropdownMenu<int>(
  menuStyle: MenuStyle(
    elevation: WidgetStatePropertyAll(AppElevation.level2),
    backgroundColor: WidgetStatePropertyAll(cs.surfaceContainer),
    shape: WidgetStatePropertyAll(
      RoundedRectangleBorder(borderRadius: BorderRadius.circular(AppRadius.xs)),
    ),
  ),
  dropdownMenuEntries: const [
    DropdownMenuEntry(value: 1, label: 'Option 1'),
    DropdownMenuEntry(value: 2, label: 'Option 2'),
    DropdownMenuEntry(value: 3, label: 'Option 3'),
  ],
  onSelected: (value) {},
)

// Popup Menu (⋮ button)
PopupMenuButton<String>(
  icon: Icon(Icons.more_vert, size: AppIconSize.md),
  itemBuilder: (context) => [
    PopupMenuItem(value: 'rename', child: Text('Rename', style: tt.labelLarge)),
    const PopupMenuDivider(),
    PopupMenuItem(value: 'delete', child: Text('Delete', style: tt.labelLarge)),
  ],
  onSelected: (value) {},
)

// Cascading (MenuAnchor + SubmenuButton)
MenuAnchor(
  menuChildren: [
    MenuItemButton(
      leadingIcon: Icon(Icons.edit, color: cs.onSurfaceVariant),
      child: Text('Edit', style: tt.labelLarge),
      onPressed: () {},
    ),
    SubmenuButton(
      menuChildren: [
        MenuItemButton(child: Text('Email'), onPressed: () {}),
        MenuItemButton(child: Text('Copy link'), onPressed: () {}),
      ],
      child: Text('Share ▶', style: tt.labelLarge),
    ),
  ],
  builder: (context, controller, child) => IconButton(
    icon: Icon(Icons.more_vert),
    onPressed: () => controller.isOpen ? controller.close() : controller.open(),
  ),
)
```
