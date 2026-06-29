import 'package:flutter/material.dart';
import '../utils/place_recommender.dart';

class PlaceFilterScreen extends StatefulWidget {
  final List<Interest> selected;

  const PlaceFilterScreen({
    super.key,
    required this.selected,
  });

  @override
  State<PlaceFilterScreen> createState() =>
      _PlaceFilterScreenState();
}

class _PlaceFilterScreenState extends State<PlaceFilterScreen> {
  late List<Interest> _selected;

  @override
  void initState() {
    super.initState();
    _selected = List.from(widget.selected);
  }

  void _toggle(Interest interest) {
    setState(() {
      if (_selected.contains(interest)) {
        _selected.remove(interest);
      } else {
        _selected.add(interest);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Filter preferences'),
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Text(
            'Interests',
            style: TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.bold,
            ),
          ),

          const SizedBox(height: 12),

          _buildCheckbox(
            'Shrines & culture',
            Interest.shrines,
          ),
          _buildCheckbox(
            'Nature & scenery',
            Interest.nature,
          ),
          _buildCheckbox(
            'Seasonal flowers',
            Interest.seasonalFlowers,
          ),
          _buildCheckbox(
            'Snow & winter activities',
            Interest.snow,
          ),
          _buildCheckbox(
            'Iconic landmarks',
            Interest.iconic,
          ),

          const SizedBox(height: 24),

          ElevatedButton(
            onPressed: () {
              Navigator.pop(context, _selected);
            },
            child: const Text('Apply filters'),
          ),
        ],
      ),
    );
  }

  Widget _buildCheckbox(String label, Interest interest) {
    return CheckboxListTile(
      value: _selected.contains(interest),
      onChanged: (_) => _toggle(interest),
      title: Text(label),
      controlAffinity: ListTileControlAffinity.leading,
    );
  }
}