import 'package:flutter/material.dart';
import '../models/forecast.dart';
import '../utils/place_recommender.dart';
import 'place_filter_screen.dart';
import '../utils/place_image_carousel.dart';

class PlaceRecommendationScreen extends StatefulWidget {
  final Forecast forecast;

  const PlaceRecommendationScreen({
    super.key,
    required this.forecast,
  });

  @override
  State<PlaceRecommendationScreen> createState() =>
      _PlaceRecommendationScreenState();
}

class _PlaceRecommendationScreenState
    extends State<PlaceRecommendationScreen> {
  List<Interest> _selectedInterests = [
    Interest.shrines,
    Interest.nature,
  ];

  @override
  Widget build(BuildContext context) {
    final rawRecommendations = PlaceRecommender.recommend(
      forecast: widget.forecast,
      interests: _selectedInterests,
    );

    final rotated = _rotateByMonth(
      rawRecommendations,
      widget.forecast.date.month,
    );

    return Scaffold(
      appBar: AppBar(
        title: const Text('Place Recommendations'),
        actions: [
          IconButton(
            icon: const Icon(Icons.filter_list),
            onPressed: () async {
              final result =
                  await Navigator.push<List<Interest>>(
                context,
                MaterialPageRoute(
                  builder: (_) => PlaceFilterScreen(
                    selected: _selectedInterests,
                  ),
                ),
              );

              if (result != null) {
                setState(() {
                  _selectedInterests = result;
                });
              }
            },
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text(
            'Based on ${widget.forecast.date.month}/${widget.forecast.date.year}',
            style: const TextStyle(
              fontSize: 13,
              color: Colors.grey,
            ),
          ),

          const SizedBox(height: 6),

          Text(
            'Crowd level: ${widget.forecast.crowdLevel}',
            style: const TextStyle(
              fontWeight: FontWeight.bold,
            ),
          ),

          const SizedBox(height: 20),

          const Text(
            'Recommended places',
            style: TextStyle(
              fontSize: 18,
              fontWeight: FontWeight.bold,
            ),
          ),

          const SizedBox(height: 12),

          ...rotated.map(_buildPlaceCard).toList(),
        ],
      ),
    );
  }

  Widget _buildPlaceCard(PlaceRecommendation recommendation) {
    return Card(
      margin: const EdgeInsets.only(bottom: 16),
      child: Padding(
        padding: const EdgeInsets.all(12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (recommendation.imageUrls.isNotEmpty)
              PlaceImageCarousel(
                images: recommendation.imageUrls,
              ),

            if (recommendation.imageUrls.isNotEmpty)
              const SizedBox(height: 12),

            Text(
              recommendation.place,
              style: const TextStyle(
                fontSize: 16,
                fontWeight: FontWeight.bold,
              ),
            ),

            const SizedBox(height: 4),

            Text(
              'Prefecture: ${recommendation.prefecture}',
              style: const TextStyle(
                fontSize: 13,
                color: Colors.grey,
              ),
            ),

            const SizedBox(height: 8),

            Text(
              recommendation.reason,
              style: const TextStyle(
                color: Colors.grey,
              ),
            ),
          ],
        ),
      ),
    );
  }

  List<PlaceRecommendation> _rotateByMonth(
    List<PlaceRecommendation> list,
    int month,
  ) {
    if (list.isEmpty) return list;

    final offset = month % list.length;

    return [
      ...list.sublist(offset),
      ...list.sublist(0, offset),
    ].take(3).toList();
  }
}