# Text Fields

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/text-fields/overview |
| Guidelines | https://m3.material.io/components/text-fields/guidelines |
| Specs | https://m3.material.io/components/text-fields/specs |

## Flutter widget mapping

| M3 variant | Flutter widget |
|-----------|-------------|
| Filled text field | `TextField` / `TextFormField` (filled InputDecoration) |
| Outlined text field | `TextField` / `TextFormField` (outlined InputDecoration) |

## When to use it

- To take text input from the user, such as a name, email or password
- When a form needs validation and error messages
- When you need a hint, label, helper text or character counter
- For free text such as a search, comment or chat message

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Full width; make sure it can scroll when the keyboard opens |
| Tablet (medium) | Fixed width (max 480dp) or a 2-column form |
| Desktop/Web (expanded) | Fixed-width form; Tab key navigation is required |

## Variants

- **Filled** — filled background (recommended default)
- **Outlined** — set apart by a border only

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Text Fields Guide" frame in Pencil.

Draw everything inside this single "Text Fields Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)
Reference: https://m3.material.io/components/text-fields/overview

---

## Frame settings
- Name: "Text Fields Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Text Fields"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · text-fields"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/text-fields/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · To take text input from the user, such as a name, email or password
  · When a form needs validation and error messages
  · When you need a hint, label, helper text or character counter

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place the 4 states of Filled and Outlined in 2 rows

  Filled row (width 180dp each):
  ┌─ Enabled ─────┐  ┌─ Focused ─────┐  ┌─ Error ───────┐  ┌─ Disabled ────┐
  │ height: 56dp   │  │ height: 56dp   │  │ height: 56dp   │  │ height: 56dp   │
  │ bg: Surface-Var│  │ bg: Surface-Var│  │ bg: Surface-Var│  │ bg: 38% opaque │
  │ corner top 4dp │  │ bottom: 2dp Pri│  │ bottom: 2dp Err│  │ bottom: 1dp Off│
  │ label: 12sp    │  │ label: Primary │  │ label: Error   │  │ label: disabled│
  │ hpad: 16dp     │  │ hpad: 16dp     │  │ error msg below│  │ hpad: 16dp     │
  └────────────────┘  └────────────────┘  └────────────────┘  └────────────────┘

  Outlined row:
  ┌─ Enabled ─────┐  ┌─ Focused ─────┐  ┌─ Error ───────┐  ┌─ Disabled ────┐
  │ height: 56dp   │  │ height: 56dp   │  │ height: 56dp   │  │ height: 56dp   │
  │ border: 1dp    │  │ border: 2dp Pri│  │ border: 2dp Err│  │ border: 1dp    │
  │ Outline color  │  │ label: Primary │  │ label: Error   │  │ 38% opacity    │
  │ corner: 4dp    │  │ corner: 4dp    │  │ corner: 4dp    │  │ corner: 4dp    │
  └────────────────┘  └────────────────┘  └────────────────┘  └────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Filled Text Field (Focused, with prefix/suffix) large and connect numbered labels:
  1. Container — surfaceContainerHighest bg, top corner 4dp
  2. Active indicator — bottom 2dp, primary (focused) / onSurfaceVariant (enabled)
  3. Label — bodySmall 12sp (floating) / bodyLarge 16sp (placeholder)
  4. Input text — bodyLarge 16sp, onSurface
  5. Leading icon (optional) — 24dp, onSurfaceVariant
  6. Trailing icon (optional) — 24dp, onSurfaceVariant (clear, visibility toggle, etc.)
  7. Prefix text (optional) — bodyLarge, onSurface (e.g. "$", "+82")
  8. Suffix text (optional) — bodyLarge, onSurface (e.g. "kg", ".com")
  9. Supporting text — bodySmall 12sp, bottom (helper / error / counter)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property                   | Filled                  | Outlined         | Token                               |
  |----------------------------|-------------------------|------------------|-------------------------------------|
  | Height                     | 56 dp                   | 56 dp            | —                                   |
  | Corner radius              | 4dp (top)               | 4 dp (all)       | —                                   |
  | Border (enabled)           | 1dp bottom              | 1dp all          | —                                   |
  | Border (focused)           | 2dp bottom, Primary     | 2dp all, Primary | colorScheme.primary                 |
  | Border (error)             | 2dp bottom, Error       | 2dp all, Error   | colorScheme.error                   |
  | Horizontal pad             | 16 dp                   | 16 dp            | —                                   |
  | Container bg               | surfaceContainerHighest | transparent      | colorScheme.surfaceContainerHighest |
  | Label (floating) TextStyle | bodySmall 12sp          | bodySmall 12sp   | textTheme.bodySmall                 |
  | Label (resting) TextStyle  | bodyLarge 16sp          | bodyLarge 16sp   | textTheme.bodyLarge                 |
  | Input TextStyle            | bodyLarge 16sp          | bodyLarge 16sp   | textTheme.bodyLarge                 |
  | Prefix / Suffix text color | onSurface               | onSurface        | colorScheme.onSurface               |
  | Icon size                  | 24 dp                   | 24 dp            | —                                   |
  | Supporting text TextStyle  | bodySmall 12sp          | bodySmall 12sp   | textTheme.bodySmall                 |
  | Error color                | error                   | error            | colorScheme.error                   |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ────────────────┐
  │  Full width, scroll with keyboard │
  │  → TextField / TextFormField      │
  └───────────────────────────────────┘

  ┌─ Tablet / medium ─────────────┐
  │  Fixed width max 480dp, 2-col │
  │  → TextField                  │
  └───────────────────────────────┘

  ┌─ Desktop / expanded ─────────┐
  │  Fixed width, Tab navigation │
  │  → TextField                 │
  └──────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Text Fields Guide" frame and register each one as a reusable component
- Lay the components out in 2 rows, gap 24px within a row, 32px between rows:

  [Row 1 — Filled]

  TextFields/Filled/Empty — Filled, empty:
  · Component name: "TextFields/Filled/Empty"
  · Height: 56dp, width: 280dp
  · Background: Surface Container Highest, top corners: 4dp
  · Bottom line: On-Surface-Variant 1dp
  · Label: 16sp, On-Surface-Variant (placeholder position)
  · Horizontal padding: 16dp

  TextFields/Filled/Populated — Filled, typing:
  · Component name: "TextFields/Filled/Populated"
  · Same structure, bottom line: Primary 2dp
  · Label: 12sp floating (top), Primary color
  · Input text: 16sp, On-Surface

  TextFields/Filled/WithIcons — Leading/Trailing icon:
  · Component name: "TextFields/Filled/WithIcons"
  · Leading icon: 24dp, On-Surface-Variant (left)
  · Trailing icon: 24dp, On-Surface-Variant (right, X or visibility)

  TextFields/Filled/WithPrefixSuffix — Prefix/Suffix text:
  · Component name: "TextFields/Filled/WithPrefixSuffix"
  · Prefix text: "₩" or "+82" (bodyLarge, On-Surface)
  · Suffix text: "kg" or ".com" (bodyLarge, On-Surface)

  [Row 2 — Outlined]

  TextFields/Outlined/Empty — Outlined, empty:
  · Component name: "TextFields/Outlined/Empty"
  · Height: 56dp, width: 280dp, background: transparent
  · Border: Outline 1dp, corner 4dp
  · Label: 16sp, On-Surface-Variant

  TextFields/Outlined/Populated — Outlined, typing:
  · Component name: "TextFields/Outlined/Populated"
  · Border: Primary 2dp
  · Label: 12sp floating, Primary color

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background: surfaceContainerHighest, radius 8px, padding 16px):
  // Filled — prefixIcon + suffixIcon
  TextField(
    decoration: InputDecoration(
      filled: true,
      labelText: 'Email',
      hintText: 'user@example.com',
      prefixIcon: Icon(Icons.email_outlined),
      suffixIcon: Icon(Icons.clear),
    ),
  )

  // Outlined — prefixText + suffixText
  TextField(
    decoration: InputDecoration(
      border: OutlineInputBorder(),
      labelText: 'Amount',
      prefixText: '₩ ',
      suffixText: 'KRW',
    ),
  )

  // Error state + helperText
  TextField(
    decoration: InputDecoration(
      border: OutlineInputBorder(),
      labelText: 'Email',
      errorText: 'Enter a valid email address',
      helperText: 'e.g. user@example.com',
    ),
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// [InputDecoration prefix/suffix options]
// prefixIcon   — icon widget on the left (Icon, 24dp)
// prefixText   — text on the left (e.g. "₩", "+82")
// prefix       — custom widget on the left (instead of prefixText/prefixIcon)
// suffixIcon   — icon widget on the right (clear, visibility, etc.)
// suffixText   — text on the right (e.g. "kg", ".com")
// suffix       — custom widget on the right
// ⚠️ prefixIcon and prefix cannot be used together; the same goes for suffix

// Filled TextField — Leading icon
TextField(
  decoration: InputDecoration(
    filled: true,
    labelText: 'Email',
    hintText: 'user@example.com',
    prefixIcon: Icon(Icons.email_outlined, size: AppIconSize.md), // 24dp
    border: UnderlineInputBorder(
      borderRadius: BorderRadius.vertical(top: Radius.circular(4)), // 4dp (token none)
    ),
  ),
)

// Filled TextField — Trailing icon (clear button)
TextField(
  controller: _controller,
  decoration: InputDecoration(
    filled: true,
    labelText: 'Search',
    suffixIcon: _controller.text.isEmpty
        ? null
        : IconButton(
            icon: const Icon(Icons.clear),
            onPressed: () => _controller.clear(),
          ),
  ),
)

// Outlined TextField — prefixText (currency, unit)
TextField(
  decoration: InputDecoration(
    border: const OutlineInputBorder(
      borderRadius: BorderRadius.all(Radius.circular(4)), // 4dp (token none)
    ),
    labelText: 'Amount',
    prefixText: '₩ ',             // text fixed to the left of the input
    suffixText: 'KRW',            // text fixed to the right of the input
    prefixStyle: TextStyle(color: cs.onSurface),
    suffixStyle: TextStyle(color: cs.onSurfaceVariant),
  ),
  keyboardType: TextInputType.number,
)

// Outlined TextField — prefixText (international dialing code)
TextField(
  decoration: InputDecoration(
    border: const OutlineInputBorder(),
    labelText: 'Phone number',
    prefixText: '+82 ',
    hintText: '010-0000-0000',
  ),
  keyboardType: TextInputType.phone,
)

// Outlined TextField — custom prefix widget (dropdown, etc.)
TextField(
  decoration: InputDecoration(
    border: const OutlineInputBorder(),
    labelText: 'Domain',
    suffix: DropdownButton<String>(
      value: _domain,
      underline: const SizedBox.shrink(),
      items: const [
        DropdownMenuItem(value: '.com', child: Text('.com')),
        DropdownMenuItem(value: '.co.kr', child: Text('.co.kr')),
      ],
      onChanged: (v) => setState(() => _domain = v!),
    ),
  ),
)

// Outlined TextField — Password (visibility toggle)
TextField(
  obscureText: _obscure,
  decoration: InputDecoration(
    border: const OutlineInputBorder(),
    labelText: 'Password',
    prefixIcon: const Icon(Icons.lock_outline),
    suffixIcon: IconButton(
      icon: Icon(_obscure ? Icons.visibility_off : Icons.visibility),
      onPressed: () => setState(() => _obscure = !_obscure),
    ),
    focusedBorder: OutlineInputBorder(
      borderSide: BorderSide(color: cs.primary, width: 2),
    ),
    errorBorder: OutlineInputBorder(
      borderSide: BorderSide(color: cs.error, width: 2),
    ),
  ),
)

// Error + Helper + Counter
TextField(
  maxLength: 50,
  decoration: InputDecoration(
    border: const OutlineInputBorder(),
    labelText: 'Nickname',
    helperText: '2–20 characters, no special characters', // shown in the normal state
    errorText: _error,                          // null shows helperText instead
    counterText: '${_value.length}/50',         // when you control it yourself
  ),
)
```
