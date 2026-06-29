import 'prefecture_tiers.dart';

String? extractPrefecture(String address) {
  for (final prefecture in prefectureTierMap.keys) {
    if (address.contains(prefecture)) {
      return prefecture;
    }
  }
  return null;
}
