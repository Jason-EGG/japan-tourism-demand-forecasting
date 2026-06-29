import 'package:flutter/material.dart';
import 'screens/home_screen.dart';

void main() {
  // app entry point
  runApp(const JapanTourismApp());
}

class JapanTourismApp extends StatelessWidget {
  const JapanTourismApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      // remove debug banner
      debugShowCheckedModeBanner: false,

      title: 'Japan Tourism Forecast',

      theme: ThemeData(
        primarySwatch: Colors.blue,
        useMaterial3: true,
      ),

      // initial screen
      home: const HomeScreen(),
    );
  }
}