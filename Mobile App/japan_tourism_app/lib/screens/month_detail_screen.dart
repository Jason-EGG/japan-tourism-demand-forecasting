import 'package:flutter/material.dart';
import '../models/forecast.dart';
import 'place_recommender_screen.dart';
import '../screens/place_search_screen.dart';

class MonthDetailScreen extends StatelessWidget {
  final Forecast forecast;

  const MonthDetailScreen({
    super.key,
    required this.forecast,
  });

  @override
  Widget build(BuildContext context) {
    final explanation =
        explainMonth(forecast.date, forecast.crowdLevel);
    final tips = travelTips(forecast.crowdLevel);
    final insights = recommendationInsights(forecast.crowdLevel);

    return Scaffold(
      appBar: AppBar(
        title: Text('${forecast.date.month}/${forecast.date.year}'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: ListView(
          children: [
            Align(
              alignment: Alignment.centerLeft,
              child: Chip(
                label: Text(
                  'Crowd: ${forecast.crowdLevel}',
                  style: const TextStyle(fontWeight: FontWeight.bold),
                ),
                backgroundColor: _crowdColor(forecast.crowdLevel),
              ),
            ),

            const SizedBox(height: 24),

            const Text(
              'Predicted arrivals',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 6),
            Text(
              forecast.predictedArrivals.toString(),
              style: Theme.of(context).textTheme.headlineMedium,
            ),

            const SizedBox(height: 32),

            const Text(
              'Why this month?',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),
            Text(explanation),

            const SizedBox(height: 32),

            const Text(
              'Traveller tips',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 12),

            ...tips.map(
              (t) => Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Icon(
                      Icons.check_circle,
                      size: 18,
                      color: Colors.green,
                    ),
                    const SizedBox(width: 8),
                    Expanded(child: Text(t)),
                  ],
                ),
              ),
            ),

            const SizedBox(height: 32),

            const Text(
              'Is this a good time to visit?',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 12),

            ...insights.map(
              (i) => Padding(
                padding: const EdgeInsets.only(bottom: 8),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Icon(
                      Icons.info_outline,
                      size: 18,
                      color: Colors.blueGrey,
                    ),
                    const SizedBox(width: 8),
                    Expanded(child: Text(i)),
                  ],
                ),
              ),
            ),

            const SizedBox(height: 20),

            ElevatedButton(
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (_) =>
                        PlaceRecommendationScreen(forecast: forecast),
                  ),
                );
              },
              child: const Text('Place recommendations'),
            ),

            ElevatedButton(
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (_) => PlaceSearchScreen(
                      forecast: forecast,
                      apiKey:
                          'AIzaSyCgJJVu-G8oZKlRSroVbP4GlU6_psfP4fE',
                    ),
                  ),
                );
              },
              child: const Text('Search places'),
            ),
          ],
        ),
      ),
    );
  }

  Color _crowdColor(String level) {
    switch (level) {
      case 'High':
        return Colors.red.shade100;
      case 'Medium':
        return Colors.orange.shade100;
      default:
        return Colors.green.shade100;
    }
  }

  String explainMonth(DateTime date, String level) {
    final m = date.month;

    if (m == 3 || m == 4) {
      return 'Spring cherry blossom season → high demand.';
    }
    if (m == 5) {
      return 'Golden Week holidays increase travel.';
    }
    if (m == 7 || m == 8) {
      return 'Summer holidays → higher tourism demand.';
    }
    if (m == 12) {
      return 'Year-end holidays drive travel.';
    }

    switch (level) {
      case 'High':
        return 'High tourism demand expected.';
      case 'Medium':
        return 'Balanced demand and crowds.';
      default:
        return 'Lower demand, fewer crowds.';
    }
  }

  List<String> travelTips(String level) {
    switch (level) {
      case 'High':
        return [
          'Book early',
          'Avoid peak hours',
          'Consider alternative cities',
        ];
      case 'Medium':
        return [
          'Book ahead',
          'Expect some queues',
        ];
      default:
        return [
          'Enjoy quieter attractions',
          'Look for cheaper deals',
        ];
    }
  }

  List<String> recommendationInsights(String level) {
    switch (level) {
      case 'High':
        return [
          'Higher prices expected',
          'Crowded attractions',
          'Good for seasonal events',
        ];
      case 'Medium':
        return [
          'Balanced experience',
          'Manageable crowds',
          'Stable pricing',
        ];
      default:
        return [
          'Best for budget travel',
          'Less crowded',
          'More flexibility',
        ];
    }
  }
}