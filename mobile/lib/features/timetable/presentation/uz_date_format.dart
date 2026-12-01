/// O'zbekcha sana formatlari (qo'shimcha `intl` paketisiz).
class UzDateFormat {
  const UzDateFormat._();

  static const _weekdays = [
    'Dushanba',
    'Seshanba',
    'Chorshanba',
    'Payshanba',
    'Juma',
    'Shanba',
    'Yakshanba',
  ];

  static const _months = [
    'yanvar',
    'fevral',
    'mart',
    'aprel',
    'may',
    'iyun',
    'iyul',
    'avgust',
    'sentabr',
    'oktabr',
    'noyabr',
    'dekabr',
  ];

  /// `Seshanba`
  static String weekday(DateTime d) => _weekdays[d.weekday - 1];

  /// `17-noyabr, 2026`
  static String dayMonthYear(DateTime d) =>
      '${d.day}-${_months[d.month - 1]}, ${d.year}';

  /// `09:05`
  static String time(DateTime d) =>
      '${d.hour.toString().padLeft(2, '0')}:${d.minute.toString().padLeft(2, '0')}';

  /// `1-dekabr, 2026 · 09:05` (qurilmaning mahalliy vaqtida).
  static String dateTime(DateTime d) {
    final local = d.toLocal();
    return '${dayMonthYear(local)} · ${time(local)}';
  }
}
