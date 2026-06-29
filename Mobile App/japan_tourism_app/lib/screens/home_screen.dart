import 'package:flutter/material.dart';
import 'forecast_overview_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFFF8F6F2),
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const SizedBox(height: 40),

              Center(
                child: Image.asset(
                  'assets/images/japan.jpg',
                  height: 220,
                ),
              ),

              const SizedBox(height: 40),

              const Text(
                'Japan Trip Forecast',
                style: TextStyle(
                  fontSize: 26,
                  fontWeight: FontWeight.bold,
                ),
              ),

              const SizedBox(height: 8),

              const Text(
                'Plan your visit with demand and crowd forecasts.',
                style: TextStyle(color: Colors.grey),
              ),

              const Spacer(),

              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (_) =>
                            const ForecastOverviewScreen(),
                      ),
                    );
                  },
                  child: const Text('View Forecasts'),
                ),
              ),

              const SizedBox(height: 12),

            ],
          ),
        ),
      ),
    );
  }
}