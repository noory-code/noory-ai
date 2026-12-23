# M3 Expressive Guide — Context node content

This file holds the content of the `context` node placed inside the **"M3 Expressive Guide"** frame
of `material-design-guide.lib.pen`.

When you design in a `.pen` file that imports the library, the AI reads this context automatically.

---

## Text for the Context node

```
# M3 Expressive Design Guide

Always follow the rules below when you design with this library imported.
The /pencil-m3-flutter:design-guide skill applies this guide automatically.

## Core principles

### Colors
- Always use Color Role variables: $primary, $onPrimary, $surface, $onSurface, $primaryContainer, etc.
- Never hardcode colors (#6750A4, etc.)
- Both the light and dark themes are then handled automatically

### Button hierarchy (only 1 Filled per screen)
1. Filled → the 1 most important action
2. FilledTonal → secondary actions
3. Elevated → when a flat layout needs separation
4. Outlined → medium-emphasis actions
5. Text → lowest emphasis, secondary/inline

### FAB
- Only 1 per screen
- Only for the single most important action
- Extended FAB: when it needs a label

### Navigation
- Mobile 2~5 destinations → NavigationBar (fixed at the bottom)
- Tablet/Desktop → NavigationRail (left)
- 5 or more destinations → NavigationDrawer

### TextField
- Default: Filled (in most cases)
- Outlined: only on complex backgrounds

### Cards
- Elevated: on a flat surface
- Filled: subtle grouping
- Outlined: on complex backgrounds

### Component ID reference
To use this library's components as a ref:
- Frame/Mobile/390: dnJUo
- TopAppBar/Small: Mv3K9
- NavigationBar/3Items: ItYES
- FAB/Default: 9XN45
- Buttons/Filled/Rounded/lg: SgybC
- TextFields/Filled/Empty: 1gP7O
- Lists/TwoLineItem: X6KcN
- Switch/On: 4cwpx
Full list: see the /pencil-m3-flutter:design-guide skill
```

---

## Pencil batch_design insertion code

Operations that add a Context node to the `M3 Expressive Guide` frame (ID: `xrgHM`):

```javascript
guideContext=I("xrgHM", {
  type: "context",
  width: 800,
  height: 400,
  content: "# M3 Expressive Design Guide\n\nAlways follow the rules below when you design with this library imported.\nThe /pencil-m3-flutter:design-guide skill applies this guide automatically.\n\n## Core principles\n\n### Colors\n- Always use Color Role variables: $primary, $onPrimary, $surface, $onSurface, etc.\n- Never hardcode colors\n\n### Button hierarchy (only 1 Filled per screen)\n1. Filled → the 1 main action\n2. FilledTonal → secondary actions\n3. Elevated → separation in a flat layout\n4. Outlined → medium emphasis\n5. Text → lowest emphasis\n\n### FAB\n- Only 1 per screen, for the single most important action\n\n### Navigation\n- Mobile 2~5: NavigationBar (fixed at the bottom)\n- Tablet/Desktop: NavigationRail\n- 5 or more: NavigationDrawer\n\n### Component IDs\n- Frame/Mobile/390: dnJUo\n- TopAppBar/Small: Mv3K9\n- NavigationBar/3Items: ItYES\n- FAB/Default: 9XN45\n- Buttons/Filled/Rounded/lg: SgybC\n- TextFields/Filled/Empty: 1gP7O\nFull list: see the /pencil-m3-flutter:design-guide skill"
})
```
