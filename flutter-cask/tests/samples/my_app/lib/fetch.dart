import 'dart:convert';
import 'package:http/http.dart' as http;

Future<({int id})> fetchData(http.Client client) async {
  final response = await client.get(Uri.parse('https://api.example.com/data'));
  return (id: jsonDecode(response.body)['id'] as int);
}
