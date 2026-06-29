import 'package:flutter/material.dart';
import '../models/forecast.dart';
import '../utils/google_places_services.dart';
import '../utils/prefecture_utils.dart';
import '../utils/prefecture_tiers.dart';
import '../utils/forecast_advisor.dart';
import '../utils/search_query_helper.dart';

class PlaceSearchScreen extends StatefulWidget {
  final Forecast forecast;
  final String apiKey;

  const PlaceSearchScreen({
    super.key,
    required this.forecast,
    required this.apiKey,
  });

  @override
  State<PlaceSearchScreen> createState() =>
      _PlaceSearchScreenState();
}

class _PlaceSearchScreenState extends State<PlaceSearchScreen> {
  final TextEditingController _controller =
      TextEditingController();

  bool _loading = false;
  List<Map<String, dynamic>> _results = [];

  Future<void> _search() async {
    if (_controller.text.trim().isEmpty) return;

    setState(() => _loading = true);

    final places = await GooglePlacesService.searchPlaces(
      query: buildSearchQuery(_controller.text),
      apiKey: widget.apiKey,
    );

    setState(() {
      _results = places;
      _loading = false;
    });
  }

  Color _advisoryBackgroundColor() {
    switch (widget.forecast.crowdLevel.toLowerCase()) {
      case 'low':
        return Colors.green.shade50;
      case 'medium':
        return Colors.orange.shade50;
      case 'high':
        return Colors.red.shade50;
      default:
        return Colors.grey.shade100;
    }
  }

  Color _advisoryBorderColor() {
    switch (widget.forecast.crowdLevel.toLowerCase()) {
      case 'low':
        return Colors.green.shade200;
      case 'medium':
        return Colors.orange.shade200;
      case 'high':
        return Colors.red.shade200;
      default:
        return Colors.grey.shade300;
    }
  }

  String? _getPlaceImageUrl(Map<String, dynamic> place) {
    final photos = place['photos'];
    if (photos == null || photos.isEmpty) return null;

    final photoRef = photos[0]['photo_reference'];
    if (photoRef == null) return null;

    return GooglePlacesService.buildPhotoUrl(
      photoReference: photoRef,
      apiKey: widget.apiKey,
    );
  }

  Widget _imageFallback() {
    return Container(
      color: Colors.grey.shade200,
      child: const Center(
        child: Icon(
          Icons.image_outlined,
          size: 40,
          color: Colors.grey,
        ),
      ),
    );
  }

  Widget _buildHint() {
    final text = _controller.text;

    if (text.isEmpty) return const SizedBox();

    if (isClearlyNonJapan(text)) {
      return Row(
        children: const [
          Icon(Icons.info_outline, size: 14, color: Colors.orange),
          SizedBox(width: 4),
          Text(
            'Showing results in Japan',
            style: TextStyle(fontSize: 12, color: Colors.orange),
          ),
        ],
      );
    }

    if (!isJapanQuery(text)) {
      return Row(
        children: const [
          Icon(Icons.public, size: 14, color: Colors.grey),
          SizedBox(width: 4),
          Text(
            'Searching in Japan',
            style: TextStyle(fontSize: 12, color: Colors.grey),
          ),
        ],
      );
    }

    return const SizedBox();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Search Places'),
      ),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Forecast crowd level: ${widget.forecast.crowdLevel}',
              style: const TextStyle(fontWeight: FontWeight.bold),
            ),

            const SizedBox(height: 12),

            TextField(
              controller: _controller,
              onChanged: (_) => setState(() {}),
              decoration: InputDecoration(
                hintText: 'e.g. shrine in Kyoto',
                suffixIcon: IconButton(
                  icon: const Icon(Icons.search),
                  onPressed: _search,
                ),
              ),
            ),

            const SizedBox(height: 6),

            _buildHint(),

            const SizedBox(height: 16),

            Expanded(
              child: _loading
                  ? const Center(
                      child: CircularProgressIndicator(),
                    )
                  : ListView.builder(
                      itemCount: _results.length,
                      itemBuilder: (_, index) =>
                          _buildPlaceCard(_results[index]),
                    ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildPlaceCard(Map<String, dynamic> place) {
    final name = place['name'] ?? 'Unknown';
    final address = place['formatted_address'] ?? '';
    final imageUrl = _getPlaceImageUrl(place);

    final prefecture = extractPrefecture(address);
    final tier =
        prefectureTierMap[prefecture] ?? PrefectureTier.low;

    final advisory = buildAdvisory(
      forecast: widget.forecast,
      tier: tier,
    );

    return Card(
      margin: const EdgeInsets.only(bottom: 14),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(12),
      ),
      clipBehavior: Clip.antiAlias,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            height: 160,
            width: double.infinity,
            child: imageUrl != null
                ? Image.network(
                    imageUrl,
                    fit: BoxFit.cover,
                    errorBuilder: (_, __, ___) =>
                        _imageFallback(),
                  )
                : _imageFallback(),
          ),

          Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  name,
                  style: const TextStyle(
                    fontSize: 16,
                    fontWeight: FontWeight.w600,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  address,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    fontSize: 13,
                    color: Colors.grey.shade600,
                  ),
                ),
                const SizedBox(height: 12),

                Container(
                  width: double.infinity,
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: _advisoryBackgroundColor(),
                    borderRadius: BorderRadius.circular(10),
                    border: Border.all(
                      color: _advisoryBorderColor(),
                    ),
                  ),
                  child: Text(advisory.message),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}