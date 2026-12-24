# FCM Full Initialization Example

```dart
class FCMService {
  Future<void> init() async {
    await _requestPermission();
    await _register();
    _setupHandlers();
    await _checkInitialMessage();
  }

  Future<void> _requestPermission() async {
    await FirebaseMessaging.instance.requestPermission();
  }

  Future<void> _register() async {
    FirebaseMessaging.instance.onRegistered.listen(updateFidOnServer);
    await FirebaseMessaging.instance.register();
  }

  void _setupHandlers() {
    FirebaseMessaging.onMessage.listen(showLocalNotification);
    FirebaseMessaging.onMessageOpenedApp.listen(handleTap);
  }

  Future<void> _checkInitialMessage() async {
    final message = await FirebaseMessaging.instance.getInitialMessage();
    if (message != null) handleTap(message);
  }
}
```
