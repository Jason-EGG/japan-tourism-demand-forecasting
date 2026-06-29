import 'package:flutter/material.dart';
import '../models/forecast.dart';
import '../utils/csv_loader.dart';
import 'recommendations_screen.dart';
import 'month_detail_screen.dart';

class ForecastOverviewScreen extends StatefulWidget {
  const ForecastOverviewScreen({super.key});

  @override
  State<ForecastOverviewScreen> createState() =>
      _ForecastOverviewScreenState();
}

class _ForecastOverviewScreenState
    extends State<ForecastOverviewScreen> {
  List<Forecast> allForecasts = [];
  bool isLoading = true;

  int? selectedYear;
  List<int> availableYears = [];

  @override
  void initState() {
    super.initState();
    _loadForecasts();
  }

  Future<void> _loadForecasts() async {
    allForecasts = await CsvLoader.loadForecasts();

    allForecasts.sort((a, b) => a.date.compareTo(b.date));

    availableYears = allForecasts
        .map((f) => f.date.year)
        .toSet()
        .toList()
      ..sort();

    selectedYear = availableYears.last;

    setState(() => isLoading = false);
  }

  List<Forecast> get yearlyForecasts {
    return allForecasts
        .where((f) => f.date.year == selectedYear)
        .toList();
  }

  List<Forecast> get visibleForecasts => yearlyForecasts;

  Forecast get peakMonth {
    return visibleForecasts.reduce(
      (a, b) =>
          a.predictedArrivals > b.predictedArrivals ? a : b,
    );
  }

  Forecast get lowestMonth {
    return visibleForecasts.reduce(
      (a, b) =>
          a.predictedArrivals < b.predictedArrivals ? a : b,
    );
  }

  int get averageArrivals {
    return visibleForecasts.fold(
          0,
          (sum, f) => sum + f.predictedArrivals,
        ) ~/
        visibleForecasts.length;
  }

  List<Forecast> get bestMonths {
    return visibleForecasts
        .where((f) => f.crowdLevel != 'High')
        .toList();
  }

  @override
  Widget build(BuildContext context) {
    if (isLoading) {
      return const Scaffold(
        body: Center(
          child: CircularProgressIndicator(),
        ),
      );
    }

    if (visibleForecasts.isEmpty) {
      return const Scaffold(
        body: Center(
          child: Text('No data available'),
        ),
      );
    }

    return Scaffold(
      appBar: AppBar(
        title: const Text('Forecast Overview'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text(
                'Year',
                style: TextStyle(fontWeight: FontWeight.bold),
              ),
              DropdownButton<int>(
                value: selectedYear,
                items: availableYears
                    .map(
                      (y) => DropdownMenuItem(
                        value: y,
                        child: Text('$y'),
                      ),
                    )
                    .toList(),
                onChanged: (value) {
                  if (value != null) {
                    setState(() => selectedYear = value);
                  }
                },
              ),
            ],
          ),

          const SizedBox(height: 16),

          Row(
            children: [
              _SummaryCard(
                title: 'Average Demand',
                value: '${averageArrivals ~/ 1000}k',
              ),
              const SizedBox(width: 12),
              _SummaryCard(
                title: 'Peak Month',
                value:
                    '${peakMonth.date.month}/${peakMonth.date.year}',
              ),
            ],
          ),

          const SizedBox(height: 12),

          Row(
            children: [
              _SummaryCard(
                title: 'Lowest Month',
                value:
                    '${lowestMonth.date.month}/${lowestMonth.date.year}',
              ),
              const SizedBox(width: 12),
              _SummaryCard(
                title: 'Peak Crowd',
                value: peakMonth.crowdLevel,
              ),
            ],
          ),

          const SizedBox(height: 30),

          const Text(
            'Best months to visit',
            style: TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.bold,
            ),
          ),

          const SizedBox(height: 8),

          bestMonths.isEmpty
              ? const Text(
                  'No low/medium crowd months',
                  style: TextStyle(color: Colors.grey),
                )
              : Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: bestMonths
                      .map(
                        (f) => Chip(
                          label:
                              Text('${f.date.month}/${f.date.year}'),
                          backgroundColor: Colors.green.shade100,
                        ),
                      )
                      .toList(),
                ),

          const SizedBox(height: 30),

          const Text(
            'Predicted demand',
            style: TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.bold,
            ),
          ),

          const SizedBox(height: 12),

          Column(
            children: visibleForecasts.map((forecast) {
              final ratio =
                  forecast.predictedArrivals /
                      peakMonth.predictedArrivals;

              return InkWell(
                onTap: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (_) =>
                          MonthDetailScreen(forecast: forecast),
                    ),
                  );
                },
                child: Padding(
                  padding:
                      const EdgeInsets.symmetric(vertical: 8),
                  child: Row(
                    children: [
                      SizedBox(
                        width: 70,
                        child: Text(
                            '${forecast.date.month}/${forecast.date.year}'),
                      ),
                      Expanded(
                        child: LinearProgressIndicator(
                          value: ratio,
                          minHeight: 10,
                        ),
                      ),
                      const SizedBox(width: 12),
                      Text(
                        forecast.crowdLevel,
                        style: const TextStyle(fontSize: 12),
                      ),
                    ],
                  ),
                ),
              );
            }).toList(),
          ),

          const SizedBox(height: 30),

          SizedBox(
            width: double.infinity,
            child: OutlinedButton(
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (_) => RecommendationsScreen(
                      forecasts: visibleForecasts,
                    ),
                  ),
                );
              },
              child: const Text('See Recommendations'),
            ),
          ),
        ],
      ),
    );
  }
}

class _SummaryCard extends StatelessWidget {
  final String title;
  final String value;

  const _SummaryCard({
    required this.title,
    required this.value,
  });

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: Container(
        padding: const EdgeInsets.all(14),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(12),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withOpacity(0.05),
              blurRadius: 8,
            ),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              title,
              style: const TextStyle(
                fontSize: 12,
                color: Colors.grey,
              ),
            ),
            const SizedBox(height: 6),
            Text(
              value,
              style: const TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
              ),
            ),
          ],
        ),
      ),
    );
  }
}