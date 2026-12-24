# Lists

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/lists/overview |
| Guidelines | https://m3.material.io/components/lists/guidelines |
| Specs | https://m3.material.io/components/lists/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| List item | `ListTile` |
| Scrollable list | `ListView` / `ListView.builder()` |
| With checkbox | `CheckboxListTile` |
| With radio | `RadioListTile` |
| With switch | `SwitchListTile` |

## When to use it

- To show a series of similar items (settings, contacts, files)
- When you need rows that combine an icon, text and a trailing action
- To show a long list that scrolls
- To choose how much to show with 1–3 lines of text

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Single-column, full-width list |
| Tablet (medium) | Keep a single column, or use a master-detail layout |
| Desktop/Web (expanded) | List-Detail layout (list and detail panel side by side) |

## Variants

- **1-line** — title only
- **2-line** — title + subtitle
- **3-line** — title + long subtitle

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Lists Guide" frame in Pencil.
Draw everything inside this single "Lists Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/lists/overview

---

## Frame settings
- Name: "Lists Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Lists"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · lists"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/lists/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To show a series of similar items (settings, contacts, files)
  · When you need rows that combine an icon, text and a trailing action
  · To choose how much to show with 1–3 lines of text

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Stack 3 variants vertically (each width 360dp), gap 16px

  ┌─ 1-line ─────────────────────────────────────────────────┐
  │  height: 56dp                                            │
  │  leading icon (48dp area): 24dp icon, On-Surface-Variant │
  │  title: "Item title"  (16sp, On-Surface)                 │
  │  trailing icon: 24dp arrow                               │
  │  hpad: 16dp                                              │
  └──────────────────────────────────────────────────────────┘

  ┌─ 2-line ─────────────────────────────────────────────────┐
  │  height: 72dp                                            │
  │  leading icon (48dp area): 24dp icon                     │
  │  title: "Item title"  (16sp, On-Surface)                 │
  │  subtitle: "Supporting text"  (14sp, On-Surface-Variant) │
  │  trailing icon: 24dp                                     │
  └──────────────────────────────────────────────────────────┘

  ┌─ 3-line ────────────────────────────────────────────────────┐
  │  height: 88dp                                               │
  │  leading image (40×40dp, corner 4dp)                        │
  │  title: "Item title"  (16sp, On-Surface)                    │
  │  subtitle: 2 lines of long text  (14sp, On-Surface-Variant) │
  │  trailing text: "time" (12sp, On-Surface-Variant)           │
  └─────────────────────────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the 2-line ListTile large and connect numbered labels:
  1. Leading element — icon or image (optional)
  2. Headline — title (16sp)
  3. Supporting text — subtitle (14sp)
  4. Trailing element — icon, text or check (optional)
  5. Divider — bottom divider (optional)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property                    | 1-line           | 2-line           | 3-line           |
  |-----------------------------|------------------|------------------|------------------|
  | Height                      | 56 dp            | 72 dp            | 88 dp            |
  | Horizontal pad              | 16 dp            | 16 dp            | 16 dp            |
  | Leading area (min width)    | 40 dp            | 40 dp            | 40 dp            |
  | Title TextStyle (M3)        | bodyLarge        | bodyLarge        | bodyLarge        |
  | Subtitle TextStyle (M3)     | —                | bodyMedium       | bodyMedium       |
  | Title color                 | onSurface        | onSurface        | onSurface        |
  | Subtitle color              | —                | onSurfaceVariant | onSurfaceVariant |
  | Leading/Trailing icon color | onSurfaceVariant | onSurfaceVariant | onSurfaceVariant |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────────┐
  │  Single-column, full-width list │
  │  → ListView + ListTile          │
  └─────────────────────────────────┘

  ┌─ Tablet / medium ───────────────┐
  │  Single column or master-detail │
  │  → ListView + ListTile          │
  └─────────────────────────────────┘

  ┌─ Desktop / expanded ────────────┐
  │  List-Detail layout             │
  │  → list and detail side by side │
  └─────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Lists Guide" frame and register each one as a reusable component
- Place 3 components side by side, gap 24px:

  Lists/OneLineItem — 1-line item:
  · Component name: "Lists/OneLineItem"
  · Height: 56dp, width: 360dp
  · Background: Surface, horizontal padding: 16dp
  · Leading: 40×40dp icon area, Headline: 16sp On-Surface
  · Trailing: 24dp icon (optional)

  Lists/TwoLineItem — 2-line item:
  · Component name: "Lists/TwoLineItem"
  · Height: 72dp, width: 360dp
  · Headline: 16sp On-Surface, Supporting: 14sp On-Surface-Variant

  Lists/ThreeLineItem — 3-line item:
  · Component name: "Lists/ThreeLineItem"
  · Height: 88dp, width: 360dp
  · Leading: 40×40dp image (corner 4dp), Trailing: 12sp On-Surface-Variant


---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  ListTile(
    leading: Icon(Icons.inbox),
    title: Text('Item title'),
    subtitle: Text('Supporting text'),
    trailing: Icon(Icons.chevron_right),
    onTap: () {},
  )

  // Scrollable list
  ListView.builder(
    itemCount: items.length,
    itemBuilder: (context, index) => ListTile(title: Text(items[index])),
  )

  // With checkbox
  CheckboxListTile(
    value: isChecked,
    onChanged: (v) => setState(() => isChecked = v!),
    title: Text('Item title'),
  )

  // With switch
  SwitchListTile(
    value: isEnabled,
    onChanged: (v) => setState(() => isEnabled = v),
    title: Text('Item title'),
    subtitle: Text('Supporting text'),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;
final tt = Theme.of(context).textTheme;

// 2-line ListTile (M3 default)
ListTile(
  contentPadding: EdgeInsets.symmetric(horizontal: AppSpacing.base),
  leading: Icon(Icons.inbox, size: AppIconSize.md, color: cs.onSurfaceVariant),
  title: Text('Item title', style: tt.bodyLarge),
  subtitle: Text('Supporting text', style: tt.bodyMedium),
  trailing: Icon(Icons.chevron_right, size: AppIconSize.md),
  titleAlignment: ListTileTitleAlignment.threeLine, // M3 default
  onTap: () {},
)

// Scrollable list
ListView.builder(
  itemCount: items.length,
  itemBuilder: (context, index) => ListTile(
    contentPadding: EdgeInsets.symmetric(horizontal: AppSpacing.base),
    title: Text(items[index]),
  ),
)

// Insert a Divider
Column(
  children: ListTile.divideTiles(
    context: context,
    tiles: items.map((item) => ListTile(title: Text(item))),
  ).toList(),
)

// CheckboxListTile
CheckboxListTile(
  value: isChecked,
  onChanged: (v) => setState(() => isChecked = v!),
  title: Text('Item title', style: tt.bodyLarge),
  subtitle: Text('Supporting text', style: tt.bodyMedium),
  controlAffinity: ListTileControlAffinity.leading, // checkbox on the left
)

// SwitchListTile
SwitchListTile(
  value: isEnabled,
  onChanged: (v) => setState(() => isEnabled = v),
  title: Text('Item title', style: tt.bodyLarge),
)

// App-wide theme
ListTileTheme(
  data: ListTileThemeData(
    contentPadding: EdgeInsets.symmetric(horizontal: 16),
    titleTextStyle: tt.bodyLarge?.copyWith(color: cs.onSurface),
    subtitleTextStyle: tt.bodyMedium?.copyWith(color: cs.onSurfaceVariant),
    iconColor: cs.onSurfaceVariant,
  ),
  child: ListView(...),
)
```
