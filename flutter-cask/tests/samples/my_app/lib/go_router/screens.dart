// What the go_router samples expect from the reader's app.
import 'package:material_ui/material_ui.dart';

const tabs = [
  BottomNavigationBarItem(icon: Icon(Icons.home), label: 'Home'),
  BottomNavigationBarItem(icon: Icon(Icons.search), label: 'Search'),
];

class MyObject {
  const MyObject();
}

class AuthNotifier extends ChangeNotifier {
  bool isLoggedIn = false;
  bool isAdmin = false;
}

final authNotifier = AuthNotifier();

/// Shows its own class name, so that a test can tell the screens apart.
class Screen extends StatelessWidget {
  const Screen({super.key});

  @override
  Widget build(BuildContext context) => Scaffold(body: Text('$runtimeType'));
}

class HomeScreen extends Screen {
  const HomeScreen({super.key});
}

class SettingsScreen extends Screen {
  const SettingsScreen({super.key});
}

class AdminScreen extends Screen {
  const AdminScreen({super.key});
}

class ProfileScreen extends Screen {
  const ProfileScreen({super.key, required this.userId});
  final String userId;
}

class UserScreen extends Screen {
  const UserScreen({super.key, required this.userId});
  final String userId;
}

class SearchScreen extends Screen {
  const SearchScreen({super.key, this.query, this.page = 1});
  final String? query;
  final int page;
}

class DetailScreen extends Screen {
  const DetailScreen({super.key, required this.data});
  final MyObject data;
}

class CategoryScreen extends Screen {
  const CategoryScreen({super.key, required this.category});
  final Enum category;
}

class ErrorScreen extends Screen {
  const ErrorScreen({super.key, this.error});
  final Exception? error;
}
