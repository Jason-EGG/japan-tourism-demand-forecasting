import 'dart:convert';
import 'package:http/http.dart' as http;

class GooglePlacesService {
  static const String _baseUrl =
      'https://maps.googleapis.com/maps/api/place/textsearch/json';

  static const String _photoBaseUrl =
      'https://maps.googleapis.com/maps/api/place/photo';

  static Future<List<Map<String, dynamic>>> searchPlaces({
    required String query,
    required String apiKey,
  }) async {
    final uri = Uri.parse(
      '$_baseUrl?query=$query&region=jp&key=$apiKey',
    );

    final response = await http.get(uri);

    if (response.statusCode != 200) {
      throw Exception('Failed to load places');
    }

    final data = json.decode(response.body);
    final results = data['results'] as List<dynamic>? ?? [];

    return results.cast<Map<String, dynamic>>();
  }

  static String buildPhotoUrl({
    required String photoReference,
    required String apiKey,
    int maxWidth = 800,
  }) {
    return '$_photoBaseUrl'
        '?maxwidth=$maxWidth'
        '&photoreference=$photoReference'
        '&key=$apiKey';
  }
}