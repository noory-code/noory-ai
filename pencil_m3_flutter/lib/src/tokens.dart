// Design Tokens — Spacing / Radius / Elevation / Icon Size / Opacity / Thickness
// Matches the Design Tokens theme in Pencil's material-design-guide.lib.pen one to one.
//
// Usage:
//   padding: EdgeInsets.all(AppSpacing.base)
//   borderRadius: BorderRadius.circular(AppRadius.md)
//   elevation: AppElevation.level1
//   size: AppIconSize.md
//   color.withValues(alpha: AppOpacity.hover)

abstract final class AppSpacing {
  /// 0 dp — no spacing
  static const double zero = 0;

  /// 2 dp — padding inside icons, minimum gap inside chips
  static const double xs = 2;

  /// 4 dp — icon gap, inside chips
  static const double sm = 4;

  /// 8 dp — gap between list items, icon gap
  static const double md = 8;

  /// 12 dp — default padding, padding inside cards
  static const double base = 12;

  /// 16 dp — content margin, gap within a section
  static const double lg = 16;

  /// 20 dp — horizontal button padding
  static const double xl = 20;

  /// 24 dp — card padding, section gap
  static const double x2l = 24;

  /// 32 dp — gap between sections
  static const double x3l = 32;

  /// 40 dp — horizontal page padding, section header gap
  static const double x4l = 40;
}

abstract final class AppRadius {
  /// 0 dp — shape/none (DataTable, square-cornered images)
  static const double none = 0;

  /// 8 dp — shape/extra-small (Chip, Tooltip, input fields)
  static const double xs = 8;

  /// 12 dp — shape/small (small Card, Menu, Snackbar)
  static const double sm = 12;

  /// 16 dp — shape/medium (Card, Dialog)
  static const double md = 16;

  /// 20 dp — shape/large (BottomSheet, Drawer)
  static const double lg = 20;

  /// 28 dp — shape/extra-large (FAB, large Card)
  static const double xl = 28;

  /// 9999 dp — shape/full — pill shape (Button, Chip, ExtendedFAB)
  static const double full = 9999;
}

abstract final class AppElevation {
  /// Level 0 — 0 dp (Scaffold background)
  static const double level0 = 0;

  /// Level 1 — 1 dp (Card, NavigationDrawer)
  static const double level1 = 1;

  /// Level 2 — 3 dp (FAB resting, DropdownMenu)
  static const double level2 = 3;

  /// Level 3 — 6 dp (FAB hover, NavigationBar)
  static const double level3 = 6;

  /// Level 4 — 8 dp (Scrim area)
  static const double level4 = 8;

  /// Level 5 — 12 dp (Dialog, BottomSheet, Modal)
  static const double level5 = 12;
}

abstract final class AppIconSize {
  /// 18 dp — leading/trailing icons in buttons, icons next to inline text
  static const double sm = 18;

  /// 20 dp — small IconButton, Chip icons
  static const double base = 20;

  /// 24 dp — default (NavigationBar, AppBar, ListTile)
  static const double md = 24;

  /// 36 dp — emphasized icons, secondary icons on empty states
  static const double lg = 36;

  /// 48 dp — main icon on empty states, onboarding
  static const double xl = 48;
}

abstract final class AppOpacity {
  /// 0.38 — Disabled content (text, icons)
  static const double disabled = 0.38;

  /// 0.08 — Hovered State Layer
  static const double hover = 0.08;

  /// 0.12 — Focused State Layer
  static const double focus = 0.12;

  /// 0.12 — Pressed State Layer
  static const double pressed = 0.12;

  /// 0.16 — Dragged State Layer
  static const double dragged = 0.16;
}

abstract final class AppButtonSize {
  /// 32 dp — Small button height
  static const double sm = 32;

  /// 40 dp — Medium button height (M3 default)
  static const double md = 40;

  /// 48 dp — Large button height
  static const double lg = 48;
}

abstract final class AppThickness {
  /// 0.5 dp — secondary Divider, hairline separators
  static const double thin = 0.5;

  /// 1 dp — default Divider, OutlinedButton, TextField outline
  static const double md = 1;

  /// 2 dp — Focused TextField, Focused OutlinedButton, emphasized border
  static const double thick = 2;
}
