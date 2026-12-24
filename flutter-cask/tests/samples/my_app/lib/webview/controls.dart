import 'package:material_ui/material_ui.dart';
import 'package:webview_flutter/webview_flutter.dart';
import 'web_view_page.dart';

/// What the samples take from the page they are written into.
abstract class PageState extends State<WebViewPage> {
  late final WebViewController controller;

  String get url => widget.url;
}

class NavigationState extends PageState {
  int _progress = 0;
  bool _isLoading = false;

  String get status => '$_isLoading $_progress';

  void navigationControl() {
    // <<skills/flutter-webview/SKILL.md > Navigation Control #1>>
  }

  // <<skills/flutter-webview/SKILL.md > Back Navigation Handling #1>>
}

class JavaScriptState extends PageState {
  bool _isLoading = true;

  void loaded() => _isLoading = false;

  void messagesFromJavaScript() {
    // <<skills/flutter-webview/SKILL.md > JavaScript to Flutter Communication #1>>
  }

  Future<void> runJavaScript() async {
    // <<skills/flutter-webview/SKILL.md > Execute JavaScript #1>>
  }

  Future<void> loadHtml() async {
    // <<skills/flutter-webview/SKILL.md > Load HTML String #1>>
  }

  // <<skills/flutter-webview/SKILL.md > Loading Indicator #1>>
}
