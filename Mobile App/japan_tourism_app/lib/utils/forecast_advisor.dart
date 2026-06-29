import '../models/forecast.dart';
import 'prefecture_tiers.dart';

class ForecastAdvisory {
  final String message;
  final List<String> alternatives;

  const ForecastAdvisory({
    required this.message,
    this.alternatives = const [],
  });
}

ForecastAdvisory buildAdvisory({
  required Forecast forecast,
  required PrefectureTier tier,
}) {
  if (forecast.crowdLevel == 'High' &&
      tier == PrefectureTier.high) {
    return const ForecastAdvisory(
      message:
          'High tourism demand expected. This region is typically busy and may experience heavy crowds.',
      alternatives: [
        'Ishikawa (Kanazawa)',
        'Gifu (Takayama)',
        'Nagano',
      ],
    );
  }

  if (forecast.crowdLevel == 'High' &&
      tier == PrefectureTier.medium) {
    return const ForecastAdvisory(
      message:
          'High tourism demand expected. This area may be busier during peak hours.',
    );
  }

  return const ForecastAdvisory(
    message:
        'Tourism demand is expected to be manageable during this period.',
  );
}