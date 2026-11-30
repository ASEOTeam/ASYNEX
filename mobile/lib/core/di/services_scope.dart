import 'package:flutter/widgets.dart';

import '../../features/timetable/data/timetable_repository.dart';

/// Ekranlarga feature repositorylarini uzatadi (bitta autentifikatsiyalangan
/// `ApiClient` asosida yaratiladi — main.dart va testlarda).
class ServicesScope extends InheritedWidget {
  const ServicesScope({
    super.key,
    required this.timetable,
    required super.child,
  });

  final TimetableRepository timetable;

  static ServicesScope of(BuildContext context) =>
      context.getInheritedWidgetOfExactType<ServicesScope>()!;

  @override
  bool updateShouldNotify(ServicesScope oldWidget) =>
      timetable != oldWidget.timetable;
}
