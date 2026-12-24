---
name: flutter-share
user-invocable: true
description: Share content via the native share sheet
metadata:
  version: "1.1.0"
  category: flutter-lib
  type: unit
  style: guide
  triggers: [share_plus, share, native share, share sheet, SNS share]
---

# Flutter Share Plus

Share text, URLs, and files via the native share sheet.

---

## Installation

```bash
flutter pub add share_plus
```

---

## Quick Reference

### Share Text

```dart
import 'package:share_plus/share_plus.dart';

// plain text
await SharePlus.instance.share(ShareParams(text: 'Text to share'));

// with subject
await SharePlus.instance.share(
  ShareParams(
    text: 'Text to share',
    subject: 'Share title',  // used as the email subject, etc.
  ),
);
```

### Share URL

```dart
await SharePlus.instance.share(ShareParams(uri: Uri.parse('https://example.com')));

// text and URL together
await SharePlus.instance.share(
  ShareParams(text: 'Check out this link!\nhttps://example.com'),
);
```

### Share Files

```dart
// single file
await SharePlus.instance.share(
  ShareParams(
    files: [XFile('/path/to/image.png')],
    text: 'Sharing a photo',
  ),
);

// multiple files
await SharePlus.instance.share(
  ShareParams(
    files: [
      XFile('/path/to/image1.png'),
      XFile('/path/to/image2.png'),
    ],
  ),
);

// share directly from memory
final bytes = await generateImage();
await SharePlus.instance.share(
  ShareParams(
    files: [XFile.fromData(bytes, mimeType: 'image/png')],
    fileNameOverrides: ['image.png'],  // the name given to XFile.fromData is mostly ignored
  ),
);
```

### Check Share Result

```dart
final result = await SharePlus.instance.share(
  ShareParams(text: 'Text to share'),
);

switch (result.status) {
  case ShareResultStatus.success:
    print('Share successful');
    break;
  case ShareResultStatus.dismissed:
    print('User dismissed');
    break;
  case ShareResultStatus.unavailable:
    print('Share unavailable');
    break;
}
```

### Specify Position (iPad)

```dart
// specify the popover origin on iPad
await SharePlus.instance.share(
  ShareParams(
    text: 'Text to share',
    sharePositionOrigin: Rect.fromLTWH(0, 0, 100, 100),
  ),
);

// based on the button's position
final box = context.findRenderObject() as RenderBox;
await SharePlus.instance.share(
  ShareParams(
    text: 'Text to share',
    sharePositionOrigin: box.localToGlobal(Offset.zero) & box.size,
  ),
);
```

### Share Button Example

```dart
Builder(  // gives the button's own context; without it the position is that of the whole page
  builder: (context) => IconButton(
    icon: Icon(Icons.share),
    onPressed: () async {
      final box = context.findRenderObject() as RenderBox;
      await SharePlus.instance.share(
        ShareParams(
          text: 'Sharing from app: https://example.com',
          sharePositionOrigin: box.localToGlobal(Offset.zero) & box.size,
        ),
      );
    },
  ),
)
```

---

## Common Issues

| Issue | Fix |
|------|------|
| iPad: the sheet opens in the middle of the screen (older versions crash) | Pass `sharePositionOrigin` |
| File share not working | Check file path permissions and MIME type |
| Text garbled | Check UTF-8 encoding |
| Result always dismissed | Result tracking on Android is limited; this is expected behavior |

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
