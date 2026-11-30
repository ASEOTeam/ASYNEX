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
}
