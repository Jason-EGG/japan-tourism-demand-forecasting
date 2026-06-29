import 'package:flutter/services.dart' show rootBundle;
import '../models/forecast.dart';

class CsvLoader {
  static Future<List<Forecast>> loadForecasts() async {
    final rawCsv =
        await rootBundle.loadString('assets/data/forecast_output.csv');

    final lines = rawCsv.split('\n');

    final List<_TempForecast> temp = [];

    for (int i = 1; i < lines.length; i++) {
      final line = lines[i].trim();
      if (line.isEmpty) continue;

      final parts = line.split(',');
      if (parts.length < 2) continue;

      final date = DateTime.parse(parts[0]);
      final arrivals = double.parse(parts[1]).round();

      temp.add(_TempForecast(date, arrivals));
    }

    final Map<int, List<_TempForecast>> byMonth = {};

    for (final forecast in temp) {
      byMonth.putIfAbsent(forecast.date.month, () => []);
      byMonth[forecast.date.month]!.add(forecast);
    }

    final List<Forecast> results = [];

    for (final entry in byMonth.entries) {
      final monthData = entry.value;

      monthData.sort((a, b) => a.arrivals.compareTo(b.arrivals));

      if (monthData.length == 1) {
        final single = monthData.first;

        results.add(
          Forecast(
            date: single.date,
            predictedArrivals: single.arrivals,
            crowdLevel: 'Medium',
          ),
        );

        continue;
      }

      final lowIdx = (monthData.length * 0.33).floor();
      final highIdx = (monthData.length * 0.66).floor();

      final lowThreshold = monthData[lowIdx].arrivals;
      final highThreshold = monthData[highIdx].arrivals;

      for (final forecast in monthData) {
        String level;

        if (forecast.arrivals <= lowThreshold) {
          level = 'Low';
        } else if (forecast.arrivals <= highThreshold) {
          level = 'Medium';
        } else {
          level = 'High';
        }

        results.add(
          Forecast(
            date: forecast.date,
            predictedArrivals: forecast.arrivals,
            crowdLevel: level,
          ),
        );
      }
    }

    results.sort((a, b) => a.date.compareTo(b.date));

    return results;
  }
}

class _TempForecast {
  final DateTime date;
  final int arrivals;

  _TempForecast(this.date, this.arrivals);
}