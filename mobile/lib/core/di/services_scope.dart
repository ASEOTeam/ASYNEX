import 'package:flutter/widgets.dart';

import '../../features/attendance/data/attendance_repository.dart';
import '../../features/grades/data/grades_repository.dart';
import '../../features/timetable/data/timetable_repository.dart';

/// Ekranlarga feature repositorylarini uzatadi (bitta autentifikatsiyalangan
/// `ApiClient` asosida yaratiladi — main.dart va testlarda).
class ServicesScope extends InheritedWidget {
  const ServicesScope({
    super.key,
    required this.timetable,
    required this.attendance,
    required this.grades,
    required super.child,
  });

  final TimetableRepository timetable;
  final AttendanceRepository attendance;
  final GradesRepository grades;

  static ServicesScope of(BuildContext context) =>
      context.getInheritedWidgetOfExactType<ServicesScope>()!;

  @override
  bool updateShouldNotify(ServicesScope oldWidget) =>
      timetable != oldWidget.timetable ||
      attendance != oldWidget.attendance ||
      grades != oldWidget.grades;
}
