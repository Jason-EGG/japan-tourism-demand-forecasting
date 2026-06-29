import '../models/forecast.dart';

enum Interest {
  shrines,
  nature,
  seasonalFlowers,
  snow,
  iconic,
}

class PlaceRecommendation {
  final String place;
  final String prefecture;
  final String reason;
  final List<String> imageUrls;

  const PlaceRecommendation({
    required this.place,
    required this.prefecture,
    required this.reason,
    required this.imageUrls,
  });
}

class PlaceRecommender {
  static List<PlaceRecommendation> recommend({
    required Forecast forecast,
    required List<Interest> interests,
  }) {
    final season = _seasonFromMonth(forecast.date.month);
    final crowd = forecast.crowdLevel;

    final avoidMajorCities = crowd == 'High';

    final List<PlaceRecommendation> results = [];

    if (interests.contains(Interest.shrines)) {
      if (!avoidMajorCities) {
        results.add(
          PlaceRecommendation(
            place: 'Fushimi Inari Taisha',
            prefecture: 'Kyoto',
            reason:
                'Iconic shrine experience when crowd pressure is manageable.',
            imageUrls: [
              'assets/images/fushimi_1.jpg',
              'assets/images/fushimi_2.jpg',
            ],
          ),
        );
      }

      results.add(
        PlaceRecommendation(
          place: 'Toshogu Shrine',
          prefecture: 'Tochigi (Nikko)',
          reason:
              'Cultural site with relatively lower crowd pressure than major hubs.',
          imageUrls: [
            'assets/images/toshogu_1.jpg',
            'assets/images/toshogu_2.jpg',
          ],
        ),
      );
    }

    if (interests.contains(Interest.nature)) {
      if (season == 'Summer' || avoidMajorCities) {
        results.add(
          PlaceRecommendation(
            place: 'Lake Ashi',
            prefecture: 'Kanagawa (Hakone)',
            reason:
                'Nature-focused destination with more open space and scenery.',
            imageUrls: [
              'assets/images/lakeashi_1.jpg',
              'assets/images/lakeashi_2.jpg',
            ],
          ),
        );
      }

      results.add(
        PlaceRecommendation(
          place: 'Kamikochi',
          prefecture: 'Nagano',
          reason:
              'Scenic alpine area suitable for quieter travel experiences.',
          imageUrls: [
            'assets/images/kamikochi_1.jpg',
            'assets/images/kamikochi_2.jpg',
          ],
        ),
      );
    }

    if (interests.contains(Interest.seasonalFlowers) &&
        season == 'Spring') {
      results.add(
        PlaceRecommendation(
          place: 'Kenrokuen Garden',
          prefecture: 'Ishikawa (Kanazawa)',
          reason:
              'Seasonal garden known for spring scenery with fewer crowds.',
          imageUrls: [
            'assets/images/kenrokuen_1.jpg',
            'assets/images/kenrokuen_2.jpg',
          ],
        ),
      );
    }

    if (interests.contains(Interest.snow) && season == 'Winter') {
      results.add(
        PlaceRecommendation(
          place: 'Hakuba',
          prefecture: 'Nagano',
          reason:
              'Popular winter sports destination with reliable snow.',
          imageUrls: [
            'assets/images/hakuba_1.jpg',
            'assets/images/hakuba_2.jpg',
          ],
        ),
      );

      results.add(
        PlaceRecommendation(
          place: 'Niseko',
          prefecture: 'Hokkaido',
          reason:
              'Well-known ski resort with strong winter conditions.',
          imageUrls: [
            'assets/images/niseko_1.jpg',
            'assets/images/niseko_2.jpg',
          ],
        ),
      );
    }

    if (interests.contains(Interest.iconic) && !avoidMajorCities) {
      results.add(
        PlaceRecommendation(
          place: 'Meiji Shrine',
          prefecture: 'Tokyo',
          reason:
              'Accessible landmark during lower to moderate crowd levels.',
          imageUrls: [
            'assets/images/meiji_1.jpg',
            'assets/images/meiji_2.jpg',
          ],
        ),
      );
    }

    if (results.isEmpty) {
      results.add(
        const PlaceRecommendation(
          place: 'Regional destinations',
          prefecture: 'Various',
          reason:
              'Regional areas offer more flexibility under current demand.',
          imageUrls: [],
        ),
      );
    }

    return results;
  }

  static String _seasonFromMonth(int month) {
    if (month >= 3 && month <= 5) return 'Spring';
    if (month >= 6 && month <= 8) return 'Summer';
    if (month >= 9 && month <= 11) return 'Autumn';
    return 'Winter';
  }
}