final List<String> japanKeywords = [
  'japan',

  'tokyo', 'osaka', 'kyoto', 'nara', 'sapporo', 'nagoya',
  'yokohama', 'kobe', 'fukuoka', 'hiroshima',

  'hokkaido', 'okinawa', 'kanagawa', 'chiba', 'saitama',
  'aichi', 'hyogo', 'nara prefecture',

  'hakone', 'nikko', 'kamakura', 'takayama', 'kanazawa',
  'kawaguchi', 'fuji', 'mt fuji', 'mount fuji',

  'shibuya', 'shinjuku', 'akihabara', 'asakusa', 'ginza',
  'gion', 'arashiyama', 'dotonbori'
];

final List<String> nonJapanKeywords = [
  'ireland', 'dublin',
  'uk', 'england', 'london',
  'france', 'paris',
  'germany', 'berlin',
  'usa', 'america', 'new york',
  'china', 'korea', 'seoul', 'taiwan'
];


bool isJapanQuery(String query) {
  final q = query.toLowerCase();
  return japanKeywords.any((k) => q.contains(k));
}


bool isClearlyNonJapan(String query) {
  final q = query.toLowerCase();
  return nonJapanKeywords.any((k) => q.contains(k));
}


String buildSearchQuery(String input) {
  final trimmed = input.trim().toLowerCase();

  if (trimmed.isEmpty) return trimmed;

  String cleaned = trimmed;

  // remove non-Japan keywords
  for (final keyword in nonJapanKeywords) {
    cleaned = cleaned.replaceAll(keyword, '');
  }

  cleaned = cleaned.trim();

  // already Japan-related → return
  if (isJapanQuery(cleaned)) {
    return cleaned;
  }

  // fallback → force Japan context
  return '$cleaned Japan';
}