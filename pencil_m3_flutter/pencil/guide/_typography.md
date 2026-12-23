# Typography

## M3 links

| Page | URL |
|--------|-----|
| Type Scale | https://m3.material.io/styles/typography/overview |
| Type Tokens | https://m3.material.io/styles/typography/fonts |

---

## Token definitions

The Pencil `typography/` tokens match Flutter's `TextTheme` one to one.

| Pencil token | Flutter | Size | LineHeight | Weight |
|------------|---------|------|-----------|--------|
| `typography/display/large` | `displayLarge` | 57sp | 1.12 | w300 |
| `typography/display/medium` | `displayMedium` | 45sp | 1.16 | w300 |
| `typography/display/small` | `displaySmall` | 36sp | 1.22 | w400 |
| `typography/headline/large` | `headlineLarge` | 32sp | 1.25 | w400 |
| `typography/headline/medium` | `headlineMedium` | 28sp | 1.29 | w400 |
| `typography/headline/small` | `headlineSmall` | 24sp | 1.33 | w400 |
| `typography/title/large` | `titleLarge` | 22sp | 1.27 | w400 |
| `typography/title/medium` | `titleMedium` | 16sp | 1.50 | w500 |
| `typography/title/small` | `titleSmall` | 14sp | 1.43 | w500 |
| `typography/body/large` | `bodyLarge` | 16sp | 1.50 | w400 |
| `typography/body/medium` | `bodyMedium` | 14sp | 1.43 | w400 |
| `typography/body/small` | `bodySmall` | 12sp | 1.33 | w400 |
| `typography/label/large` | `labelLarge` | 14sp | 1.43 | w500 |
| `typography/label/medium` | `labelMedium` | 12sp | 1.33 | w500 |
| `typography/label/small` | `labelSmall` | 11sp | 1.45 | w500 |

---

## Flutter usage

### 1. Set up ThemeData (AppTheme)

**File**: `lib/src/theme.dart` → `AppTheme`

`AppTheme.light` and `AppTheme.dark` already contain the `TextTheme`.
There is nothing else to set up.

```dart
// Set up MaterialApp
MaterialApp(
  theme: AppTheme.light,
  darkTheme: AppTheme.dark,
  themeMode: ThemeMode.system,
)
```

### 2. Read text styles in a widget

```dart
// Basic access
Theme.of(context).textTheme.bodyMedium      // 14sp, w400
Theme.of(context).textTheme.titleLarge      // 22sp, w400
Theme.of(context).textTheme.labelSmall      // 11sp, w500

// Examples
Text(
  'Title',
  style: Theme.of(context).textTheme.headlineMedium,
)

Text(
  'Body',
  style: Theme.of(context).textTheme.bodyMedium?.copyWith(
    color: Theme.of(context).colorScheme.onSurfaceVariant,
  ),
)
```

### 3. Which style to use when

| Use | TextTheme | Pencil token |
|------|-----------|------------|
| Large title at the top of a screen | `displayLarge` | display/large |
| Page title | `headlineLarge` | headline/large |
| Card title | `titleMedium` | title/medium |
| Body text | `bodyMedium` | body/medium |
| Supporting text | `bodySmall` | body/small |
| Button label | `labelLarge` | label/large |
| Caption, badge | `labelSmall` | label/small |

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Typography Guide" frame in Pencil.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/styles/typography/overview

---

## Frame settings
- Name: "Typography Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Typography"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · Type Scale"  (14px, On-Surface-Variant)
- Link: "m3.material.io/styles/typography/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — Type Scale
- Subheading: "Type Scale"  (20px, 600)
- 15 styles stacked vertically, each row:

  [category tag 80px] [sample text "The quick brown fox"] [size and weight]

  · Display Large   — 57sp, w300 — "The quick brown fox"  (57px)
  · Display Medium  — 45sp, w300 — "The quick brown fox"  (45px)
  · Display Small   — 36sp, w400 — "The quick brown fox"  (36px)
  · Headline Large  — 32sp, w400 — "The quick brown fox"  (32px)
  · Headline Medium — 28sp, w400 — "The quick brown fox"  (28px)
  · Headline Small  — 24sp, w400 — "The quick brown fox"  (24px)
  · Title Large     — 22sp, w400 — "The quick brown fox"  (22px)
  · Title Medium    — 16sp, w500 — "The quick brown fox"  (16px)
  · Title Small     — 14sp, w500 — "The quick brown fox"  (14px)
  · Body Large      — 16sp, w400 — "The quick brown fox"  (16px)
  · Body Medium     — 14sp, w400 — "The quick brown fox"  (14px)
  · Body Small      — 12sp, w400 — "The quick brown fox"  (12px)
  · Label Large     — 14sp, w500 — "The quick brown fox"  (14px)
  · Label Medium    — 12sp, w500 — "The quick brown fox"  (12px)
  · Label Small     — 11sp, w500 — "The quick brown fox"  (11px)

  All text: On-Surface

---

## Section 3 — Usage Guide
- Subheading: "Usage Guide"  (20px, 600)
- Table:
  | Use | Style | Pencil token |
  |------|-------|------------|
  | Large title at the top of a screen | displayLarge | typography/display/large |
  | Page title | headlineLarge | typography/headline/large |
  | Card title | titleMedium | typography/title/medium |
  | Body text | bodyMedium | typography/body/medium |
  | Supporting text | bodySmall | typography/body/small |
  | Button label | labelLarge | typography/label/large |
  | Caption, badge | labelSmall | typography/label/small |

---

## Section 4 — Flutter Usage
- Subheading: "Flutter Usage"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Read the TextTheme
  final tt = Theme.of(context).textTheme;

  Text('Page title', style: tt.headlineLarge)
  Text('Card title',  style: tt.titleMedium)
  Text('Body',       style: tt.bodyMedium)
  Text('Caption',    style: tt.labelSmall)

  // Combined with a color
  Text(
    'Supporting text',
    style: tt.bodySmall?.copyWith(
      color: Theme.of(context).colorScheme.onSurfaceVariant,
    ),
  )
