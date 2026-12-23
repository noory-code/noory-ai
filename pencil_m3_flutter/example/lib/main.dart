import 'package:flutter/material.dart';

void main() {
  runApp(const DatePickerApp());
}

class DatePickerApp extends StatelessWidget {
  const DatePickerApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorSchemeSeed: Colors.blue, // A plain blue scheme
      ),
      home: const DatePickerExample(),
    );
  }
}

// Stateful, because it opens a calendar and keeps the picked date.
class DatePickerExample extends StatefulWidget {
  const DatePickerExample({super.key});

  @override
  State<DatePickerExample> createState() => _DatePickerExampleState();
}

class _DatePickerExampleState extends State<DatePickerExample> {
  DateTime? _selectedDate; // The date the user picked

  // Opens the calendar
  Future<void> _selectDate(BuildContext context) async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: DateTime.now(), // Date selected when the calendar opens (today)
      firstDate: DateTime(2000), // Earliest date that can be picked
      lastDate: DateTime(2100), // Latest date that can be picked
      // 💡 Tip: you can also replace the help text at the top of the calendar.
      helpText: 'Select a booking date',
      cancelText: 'Cancel',
      confirmText: 'OK',
    );

    // The user picked a date and pressed OK (did not cancel)
    if (picked != null && picked != _selectedDate) {
      setState(() {
        _selectedDate = picked; // Rebuild to show the new date.
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Basic date picker')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            // Shows the picked date
            Text(
              _selectedDate == null
                  ? 'No date selected yet.'
                  : 'Selected date: ${_selectedDate!.year}-${_selectedDate!.month}-${_selectedDate!.day}',
              style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 30),

            // Button that opens the calendar
            FilledButton.icon(
              onPressed: () => _selectDate(context),
              icon: const Icon(Icons.calendar_today),
              label: const Text('Select date'),
            ),
          ],
        ),
      ),
    );
  }
}
