import 'package:flutter_test/flutter_test.dart';
import 'package:my_app/freezed/company.dart';
import 'package:my_app/freezed/json_key.dart' as json_key;
import 'package:my_app/freezed/json_type_key.dart' as type_key;
import 'package:my_app/freezed/json_union.dart' as union;
import 'package:my_app/freezed/options.dart' as options;
import 'package:my_app/freezed/union_types.dart';
import 'package:my_app/freezed/user.dart';
import 'package:my_app/freezed/validation.dart' as validation;

void main() {
  test('copies', () {
    expect(renameUser(), const User(id: '1', name: 'Lee'));
    const company = Company(name: 'A', director: Director(name: 'Kim'));
    expect(renameDirector(company).director.name, 'New Director');
  });

  test('JSON matches the comments in the guide', () {
    expect(json_key.readAndWrite(), {'id': '1', 'user_name': 'Kim'});
    expect(const union.Response.data('hello').toJson(), {'runtimeType': 'data', 'value': 'hello'});
    expect(const type_key.Response.data('hello').toJson(), {'type': 'Data', 'value': 'hello'});
  });

  test('options', () {
    expect(options.changeField().name, 'Lee');
    expect(options.useDefaults().fontSize, 16);
    expect(() => const options.User([1]).ids.add(2), throwsUnsupportedError);
    expect(() => validation.User(name: 'Kim', age: int.parse('-1')), throwsA(isA<AssertionError>()));
  });

  test('pattern matching', () {
    expect(describe(const Result.success(3)), 'Success: 3');
    expect(describe(const Result.loading()), 'Loading...');
  });
}
