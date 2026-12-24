import 'package:freezed_annotation/freezed_annotation.dart';
import 'user.dart';

part 'company.freezed.dart';

// <<skills/flutter-freezed/references/basic-usage.md > Deep Copy (nested objects) #1 | until // modify>>

Company renameDirector(Company company) {
  // <<skills/flutter-freezed/references/basic-usage.md > Deep Copy (nested objects) #1 | from // modify>>
  return newCompany;
}

User renameUser() {
  // <<skills/flutter-freezed/references/basic-usage.md > Basic Usage #1>>
  return updated;
}
