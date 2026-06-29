class Forecast {
  final DateTime date;
  final int predictedArrivals;
  final String crowdLevel;

  Forecast({
    required this.date,
    required this.predictedArrivals,
    required this.crowdLevel,
  });

  @override
  String toString() {
    return 'Forecast(date: $date, arrivals: $predictedArrivals, crowd: $crowdLevel)';
  }
}