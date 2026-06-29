enum PrefectureTier { high, medium, low }

// group prefecture by demand tier
const Map<String, PrefectureTier> prefectureTierMap = {
  // high-demand
  'Tokyo': PrefectureTier.high,
  'Osaka': PrefectureTier.high,
  'Chiba': PrefectureTier.high,
  'Kyoto': PrefectureTier.high,
  'Fukuoka': PrefectureTier.high,
  'Kanagawa': PrefectureTier.high,
  'Nara': PrefectureTier.high,
  'Yamanashi': PrefectureTier.high,

  // medium-demand
  'Aichi': PrefectureTier.medium,
  'Hokkaido': PrefectureTier.medium,
  'Hyogo': PrefectureTier.medium,
  'Okinawa': PrefectureTier.medium,
  'Oita': PrefectureTier.medium,
  'Hiroshima': PrefectureTier.medium,
  'Shizuoka': PrefectureTier.medium,
  'Gifu': PrefectureTier.medium,
  'Nagano': PrefectureTier.medium,
  'Ishikawa': PrefectureTier.medium,

  // others default to low
};