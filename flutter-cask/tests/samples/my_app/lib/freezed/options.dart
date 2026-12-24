import 'package:freezed_annotation/freezed_annotation.dart';

part 'options.freezed.dart';

// <<skills/flutter-freezed/references/options.md > @Freezed Annotation #1 | { ... } -> { const factory User(List<int> ids) = _User; }>>

// <<skills/flutter-freezed/references/options.md > @unfreezed (Mutable Class) #1 | until final user>>

// <<skills/flutter-freezed/references/options.md > @Default (Default Values) #1 | until final settings>>

MutableUser changeField() {
  // <<skills/flutter-freezed/references/options.md > @unfreezed (Mutable Class) #1 | from final user>>
  return user;
}

Settings useDefaults() {
  // <<skills/flutter-freezed/references/options.md > @Default (Default Values) #1 | from final settings>>
  return settings;
}
