import 'package:flutter/material.dart';
import '../models/forecast.dart';

class RecommendationsScreen extends StatelessWidget {
  final List<Forecast> forecasts;

  const RecommendationsScreen({
    super.key,
    required this.forecasts,
  });

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Recommendations'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: const [
          _TipCard(
            title: 'Best Months to Visit',
            subtitle:
                'March – May: Comfortable weather, moderate demand.',
            icon: Icons.eco,
          ),
          _TipCard(
            title: 'Avoid Very Crowded Periods',
            subtitle:
                'Golden Week (late April–early May) and August.',
            icon: Icons.warning_amber,
          ),
          _TipCard(
            title: 'Budget-Friendly Months',
            subtitle:
                'January – February: Lower demand, cheaper prices.',
            icon: Icons.savings,
          ),
        ],
      ),
    );
  }
}

class _TipCard extends StatelessWidget {
  final String title;
  final String subtitle;
  final IconData icon;

  const _TipCard({
    required this.title,
    required this.subtitle,
    required this.icon,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            Icon(
              icon,
              size: 28,
              color: Colors.blue,
            ),
            const SizedBox(width: 12),
            Expanded(
              child: Column(
                crossAxisAlignment:
                    CrossAxisAlignment.start,
                children: [
                  Text(
                    title,
                    style: const TextStyle(
                      fontWeight: FontWeight.bold,
                      fontSize: 16,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Text(
                    subtitle,
                    style: const TextStyle(
                      color: Colors.grey,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}