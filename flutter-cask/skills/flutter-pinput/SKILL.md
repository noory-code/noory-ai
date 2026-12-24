---
name: flutter-pinput
user-invocable: true
description: PIN/OTP code input widget
metadata:
  version: "1.1.0"
  category: flutter-lib
  type: unit
  style: guide
  triggers: [pinput, PIN input, OTP, verification code, 6-digit code]
---

# Flutter Pinput

A PIN/OTP code input widget for MFA authentication and SMS verification flows.

---

## Installation

```bash
flutter pub add pinput
```

> pinput 7 works with the `material_ui` package. If your app imports `package:flutter/material.dart`,
> install `pinput:^6.0.2`.

---

## Quick Reference

### Basic Usage

```dart
import 'package:pinput/pinput.dart';

final pinController = TextEditingController();
final focusNode = FocusNode();

Pinput(
  length: 6,
  controller: pinController,
  focusNode: focusNode,
  onCompleted: (pin) {
    print('Completed: $pin');
    verifyOtp(pin);
  },
  onChanged: (value) {
    print('Changed: $value');
  },
)
```

### Custom Style

```dart
final defaultPinTheme = PinTheme(
  width: 56,
  height: 56,
  textStyle: TextStyle(
    fontSize: 22,
    fontWeight: FontWeight.w600,
  ),
  decoration: BoxDecoration(
    borderRadius: BorderRadius.circular(8),
    border: Border.all(color: Colors.grey[300]!),
  ),
);

final focusedPinTheme = defaultPinTheme.copyWith(
  decoration: defaultPinTheme.decoration!.copyWith(
    border: Border.all(color: Colors.blue, width: 2),
  ),
);

final submittedPinTheme = defaultPinTheme.copyWith(
  decoration: defaultPinTheme.decoration!.copyWith(
    color: Colors.grey[100],
  ),
);

final errorPinTheme = defaultPinTheme.copyWith(
  decoration: defaultPinTheme.decoration!.copyWith(
    border: Border.all(color: Colors.red),
  ),
);

Pinput(
  length: 6,
  controller: pinController,
  defaultPinTheme: defaultPinTheme,
  focusedPinTheme: focusedPinTheme,
  submittedPinTheme: submittedPinTheme,
  errorPinTheme: errorPinTheme,
  pinputAutovalidateMode: PinputAutovalidateMode.onSubmit,
  validator: (value) {
    return value == '123456' ? null : 'Invalid code';
  },
)
```

### Underline Style

```dart
final defaultPinTheme = PinTheme(
  width: 56,
  height: 56,
  textStyle: TextStyle(fontSize: 22, fontWeight: FontWeight.w600),
  decoration: BoxDecoration(
    border: Border(
      bottom: BorderSide(color: Colors.grey[300]!, width: 2),
    ),
  ),
);
```

### Circle Style

```dart
final defaultPinTheme = PinTheme(
  width: 56,
  height: 56,
  textStyle: TextStyle(fontSize: 22),
  decoration: BoxDecoration(
    shape: BoxShape.circle,
    border: Border.all(color: Colors.grey[300]!),
  ),
);
```

### Error State Handling

```dart
import 'package:flutter/services.dart';  // HapticFeedback

bool hasError = false;

Pinput(
  length: 6,
  controller: pinController,
  forceErrorState: hasError,
  errorPinTheme: errorPinTheme,
  onCompleted: (pin) async {
    final success = await verifyOtp(pin);
    if (!mounted) return;
    setState(() => hasError = !success);
    if (!success) {
      pinController.clear();
      // haptic feedback
      HapticFeedback.heavyImpact();
    }
  },
)
```

### SMS Auto-fill

On iOS it works without code. On Android, add `smart_auth` (`flutter pub add smart_auth`) and hand Pinput
an object that reads the code:

```dart
import 'package:smart_auth/smart_auth.dart';

class SmsCodeReader implements SmsRetriever {
  @override
  bool get listenForMultipleSms => false;

  // shows the system dialog that asks the user to allow reading this one message
  @override
  Future<String?> getSmsCode() async {
    final result = await SmartAuth.instance.getSmsWithUserConsentApi();
    return result.data?.code;
  }

  @override
  Future<void> dispose() => SmartAuth.instance.removeUserConsentApiListener();
}

// create it once, for example in initState
final smsCodeReader = SmsCodeReader();

Pinput(
  length: 6,
  controller: pinController,
  smsRetriever: smsCodeReader,
  onCompleted: (pin) => verifyOtp(pin),
)
```

### Input Restrictions

```dart
import 'package:flutter/services.dart';  // FilteringTextInputFormatter

Pinput(
  length: 6,
  controller: pinController,
  inputFormatters: [
    FilteringTextInputFormatter.digitsOnly,  // digits only
  ],
  keyboardType: TextInputType.number,
  obscureText: true,  // hide input like a password
  obscuringCharacter: '●',
)
```

---

## Common Issues

| Issue | Fix |
|------|------|
| Keyboard not opening | Call focusNode.requestFocus() |
| Auto-fill not working | Check that the SMS format has the code at the end |
| Paste not working | Supported by default; check that the length is correct |
| Style inconsistency | Use copyWith to maintain a consistent theme |
| Missing dispose | Always dispose the controller and focusNode |

---

## MFA Page Example

See [references/mfa-example.md](references/mfa-example.md)

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
