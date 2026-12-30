/// Normalizes a name.
String normalizeName(String value) {
  return value
      .trim()
      .split(RegExp(r'\s+'))
      .join(' ')
      .toLowerCase()
      .split(' ')
      .map((word) {
        if (word.isEmpty) return word;

        return '${word[0].toUpperCase()}${word.substring(1)}';
      })
      .join(' ');
}
