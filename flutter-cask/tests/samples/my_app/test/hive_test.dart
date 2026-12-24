import 'dart:io';
import 'package:flutter_test/flutter_test.dart';
import 'package:hive_ce/hive_ce.dart';
import 'package:my_app/hive/boxes.dart';
import 'package:my_app/hive/user.dart';

void main() {
  test('boxes', () async {
    final directory = Directory.systemTemp.createTempSync('hive-');
    addTearDown(() => directory.deleteSync(recursive: true));
    Hive.init(directory.path);
    Hive.registerAdapter(UserAdapter());
    await Hive.openBox('settings');
    await Hive.openBox<User>('users');

    expect(await keyValue(), 'dark');
    expect(typedBox().map((user) => user.name), containsAll(['Lee', 'Park']));
    await lazyBox();
    await Hive.close();
  });
}
