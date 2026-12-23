# Date Pickers

## M3 links

| Page | URL |
|--------|-----|
| Overview | https://m3.material.io/components/date-pickers/overview |
| Guidelines | https://m3.material.io/components/date-pickers/guidelines |
| Specs | https://m3.material.io/components/date-pickers/specs |

## Flutter widget mapping

| M3 variant | Flutter widget | Notes |
|-----------|-------------|------|
| Modal calendar | `showDatePicker()` | Uses `DatePickerDialog` internally |
| Modal input | `showDatePicker(initialEntryMode: DatePickerEntryMode.input)` | Text input mode |
| Docked | `CalendarDatePicker` (build it yourself) | ⚠️ Flutter does not support M3 Docked |
| Date range | `showDateRangePicker()` | |

> ⚠️ **Docked DatePicker**: it is in the Material Design 3 spec, but Flutter does not officially support it (GitHub Issue #114088). Place a `CalendarDatePicker` widget yourself instead.

## When to use it

- When the user must pick a specific date (single or range)
- When you need a date range, such as a flight booking or hotel check-in
- To offer the calendar UI for nearby dates and input mode for distant ones
- When the allowed range of past, present and future dates must be limited

## Responsive guidelines

| Screen size | Recommendation |
|----------|---------|
| Mobile (compact) | Modal calendar dialog (`showDatePicker`) |
| Tablet (medium) | Docked (inline) calendar — build it with `CalendarDatePicker` |
| Desktop/Web (expanded) | Docked calendar, inline in the form — build it with `CalendarDatePicker` |

## Variants

- **Modal calendar** — calendar dialog
- **Modal input** — typed text (with an icon that switches modes)
- **Docked** — ⚠️ in the M3 spec, not supported by Flutter. Build it inline with the `CalendarDatePicker` widget
- **Date range** — pick a start and an end date

---

## Pencil Prompt

Paste the prompt below into Pencil AI to generate the guide frame.

---

Follow the instructions below to create the "Date Pickers Guide" frame in Pencil.
Draw everything inside this single "Date Pickers Guide" frame, including the components in Section 7.
Colors: use the M3 Color Scheme tokens in material-design-guide.lib.pen ($primary, $surface, $onSurface, $outlineVariant, etc.)

Reference: https://m3.material.io/components/date-pickers/overview

---

## Frame settings
- Name: "Date Pickers Guide"
- Background: Surface
- Layout: vertical, section gap 48px, horizontal padding 40px

---

## Section 1 — Header
- Title: "Date Pickers"  (32px, bold, On-Surface)
- Subtitle: "Material Design 3 · date-pickers"  (14px, On-Surface-Variant)
- Link: "m3.material.io/components/date-pickers/overview"  (12px, Primary)
- Divider: full width, 1px, Outline Variant

---

## Section 2 — When to use
- Subheading: "When to use"  (20px, 600)
- Bullet list:
  · When the user must pick a specific date (single or range)
  · When you need a date range, such as a flight booking or hotel check-in
  · When the allowed range of past, present and future dates must be limited

---

## Section 3 — Variants
- Subheading: "Variants"  (20px, 600)
- Place 2 variants side by side, gap 24px

  ┌─ Modal Calendar ─────────────────────────────────┐
  │  Dialog (360×560dp)                              │
  │  Background: Surface Container High, corner 28dp │
  │  Header: "Select date" (24sp)                    │
  │  Year/month navigation bar                       │
  │  7×6 date grid                                   │
  │  Selected date: circle (Primary, 40dp)           │
  │  Bottom: Cancel/OK buttons (TextButton)          │
  └──────────────────────────────────────────────────┘

  ┌─ Modal Input ────────────────────────────────────┐
  │  Dialog (360×240dp)                              │
  │  Background: Surface Container High, corner 28dp │
  │  Top: "Enter date"                               │
  │  Text field: "mm/dd/yyyy"                        │
  │  Top right: calendar icon (switches mode)        │
  │  Bottom: Cancel/OK buttons                       │
  └──────────────────────────────────────────────────┘

  ┌─ Date Range ───────────────────────────────────┐
  │  Full screen (Mobile) or dialog                │
  │  Top: "Select range"                           │
  │  Start to end date highlighted (Primary range) │
  │  Bottom: Save button                           │
  └────────────────────────────────────────────────┘

  ┌─ Docked ───────────────────────────────┐
  │  ⚠️ M3 spec / not supported by Flutter │
  │  Built by placing a CalendarDatePicker │
  │  Inline calendar grid                  │
  │  Selected date: 40dp Primary circle    │
  └────────────────────────────────────────┘

---

## Section 4 — Anatomy
- Subheading: "Anatomy"  (20px, 600)
- Draw the Modal Calendar large and connect numbered labels:
  1. Dialog container — corner 28dp, surfaceContainerHigh
  2. Header — labelSmall, onSurfaceVariant ("Select date")
  3. Month/year navigation — labelLarge, onSurfaceVariant
  4. Day of week labels — bodySmall, onSurface
  5. Date grid — date cells 40×40dp, bodySmall
  6. Selected date — primary background circular 40dp, onPrimary text
  7. Today (not selected) — circle with a primary border
  8. Action buttons — TextButton (Cancel/OK)

---

## Section 5 — Specs
- Subheading: "Specs"  (20px, 600)
- Table:
  | Property            | Value                | Token                            |
  |---------------------|----------------------|----------------------------------|
  | Dialog corner       | 28 dp                | AppRadius.xl                     |
  | Selected circle     | 40 dp                | —                                |
  | Date cell size      | 40 × 40 dp           | —                                |
  | Header TextStyle    | labelSmall           | textTheme.labelSmall             |
  | Day label TextStyle | bodySmall            | textTheme.bodySmall              |
  | Selected bg         | primary              | colorScheme.primary              |
  | Selected text       | onPrimary            | colorScheme.onPrimary            |
  | Today ring          | primary              | colorScheme.primary              |
  | Container bg        | surfaceContainerHigh | colorScheme.surfaceContainerHigh |
  | Entry mode toggle   | DatePickerEntryMode  | —                                |

---

## Section 6 — Responsive
- Subheading: "Responsive"  (20px, 600)
- Three boxes side by side (equal width):

  ┌─ Mobile / compact ──────────┐
  │  Modal calendar dialog      │
  │  → showDatePicker()         │
  └─────────────────────────────┘

  ┌─ Tablet / medium ────────────────┐
  │  Docked (inline)                 │
  │  → CalendarDatePicker            │
  │  ⚠️ Build it yourself in Flutter │
  └──────────────────────────────────┘

  ┌─ Desktop / expanded ─────────────┐
  │  Docked calendar, inline in form │
  │  → CalendarDatePicker            │
  │  ⚠️ Build it yourself in Flutter │
  └──────────────────────────────────┘

---

## Section 7 — Component
- Subheading: "Component"  (20px, 600)
- Draw the components below inside this "Date Pickers Guide" frame and register each one as a reusable component
- Place 4 components side by side, gap 24px:

  DatePicker/Modal — calendar dialog:
  · Component name: "DatePicker/Modal"
  · Width: 360dp, background: Surface Container High, corner: 28dp
  · Header height: 120dp, header background: Primary Container
  · Date cells: 40×40dp
  · Selected date: Primary background (corner 20dp), On-Primary text

  DatePicker/Input — text input:
  · Component name: "DatePicker/Input"
  · Width: 360dp, background: Surface Container High, corner: 28dp
  · Text field input "mm/dd/yyyy"
  · Calendar icon at the top right (switches mode)

  DatePicker/Range — range selection:
  · Component name: "DatePicker/Range"
  · Start to end date highlighted (Primary Container background)
  · Start/end dates: Primary circle
  · Save button (On-Surface)

  DatePicker/Docked — inline calendar (CalendarDatePicker):
  · Component name: "DatePicker/Docked"
  · ⚠️ M3 spec / not supported by Flutter's showDatePicker → place a CalendarDatePicker yourself
  · Shows the calendar grid, background: Surface Container High
  · Selected date: Primary background, On-Primary text

---

## Section 8 — Flutter Widget
- Subheading: "Flutter Widget"  (20px, 600)
- Code box (background surfaceContainerHighest, radius 8px, padding 16px):
  // Modal calendar (default)
  final date = await showDatePicker(
    context: context,
    initialDate: DateTime.now(),
    firstDate: DateTime(2000),
    lastDate: DateTime(2100),
  );

  // Input mode
  final date = await showDatePicker(
    context: context,
    initialDate: DateTime.now(),
    firstDate: DateTime(2000),
    lastDate: DateTime(2100),
    initialEntryMode: DatePickerEntryMode.input,
  );

  // Date range
  final range = await showDateRangePicker(
    context: context,
    firstDate: DateTime(2000),
    lastDate: DateTime(2100),
  );

  // Docked/inline (CalendarDatePicker)
  CalendarDatePicker(
    initialDate: DateTime.now(),
    firstDate: DateTime(2000),
    lastDate: DateTime(2100),
    onDateChanged: (date) {},
  )

---

## Flutter Usage

```dart
import 'package:<app>/src/design/<appname>_ui.dart';

final cs = Theme.of(context).colorScheme;

// Modal Calendar — pick a single date (default)
final date = await showDatePicker(
  context: context,
  initialDate: DateTime.now(),
  firstDate: DateTime(2000),
  lastDate: DateTime(2100),
  helpText: 'Select date',
  builder: (context, child) => Theme(
    data: Theme.of(context).copyWith(
      colorScheme: cs.copyWith(surface: cs.surfaceContainerHigh),
      dialogTheme: DialogThemeData(
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(AppRadius.xl), // 28dp
        ),
      ),
    ),
    child: child!,
  ),
);

// Input mode — type the date on the keyboard
final date = await showDatePicker(
  context: context,
  initialDate: DateTime.now(),
  firstDate: DateTime(2000),
  lastDate: DateTime(2100),
  initialEntryMode: DatePickerEntryMode.input,
  helpText: 'Enter date',
  fieldHintText: 'mm/dd/yyyy',
);

// selectableDayPredicate — limit the dates (today and later only)
final date = await showDatePicker(
  context: context,
  initialDate: DateTime.now(),
  firstDate: DateTime.now(),
  lastDate: DateTime(2100),
  selectableDayPredicate: (DateTime day) {
    // Only today and future dates can be picked
    final today = DateTime.now();
    return !day.isBefore(DateTime(today.year, today.month, today.day));
  },
);

// Date Range Picker — pick a range
final range = await showDateRangePicker(
  context: context,
  firstDate: DateTime(2000),
  lastDate: DateTime(2100),
  saveText: 'Select',
  builder: (context, child) => child!,
);
// Read the start and end dates from range?.start and range?.end

// CalendarDatePicker — Docked/inline
// ⚠️ To build an M3 Docked DatePicker in Flutter, place this widget yourself
CalendarDatePicker(
  initialDate: DateTime.now(),
  firstDate: DateTime(2000),
  lastDate: DateTime(2100),
  onDateChanged: (DateTime date) {
    // Handle the date change
  },
)
```
