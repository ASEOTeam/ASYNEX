import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

import 'mock/mock_attendance.dart';
import 'mock/mock_grades.dart';
import 'mock/mock_notifications.dart';
import 'mock/mock_timetable.dart';

/// Backend hali ishga tushmaganda ishlatiladigan, docs/API_CONTRACTS.md ga
/// mos javob qaytaruvchi soxta server (`--dart-define=USE_MOCK_API=true`).
///
/// Demo ma'lumotlar (faqat mock rejim uchun, haqiqiy akkaunt emas):
/// - Aktivatsiya: `STU2026101` / kod `K9M4P7X2W8`
/// - Login: `STU2026500` / `ValidStudentPassword!2026`
///   (yoki aktivatsiyadan keyin `STU2026101` va yangi parol)
class MockBackend {
  MockBackend({
    this.latency = const Duration(milliseconds: 600),
    Map<String, dynamic>? Function(DateTime date)? timetableBuilder,
    List<Map<String, dynamic>>? Function()? attendanceBuilder,
    List<Map<String, dynamic>>? Function()? gradesBuilder,
    List<Map<String, dynamic>>? Function()? notificationsBuilder,
  }) : timetableBuilder = timetableBuilder ?? mockTimetableFor,
       attendanceBuilder =
           attendanceBuilder ?? (() => mockAttendanceRecords(DateTime.now())),
       gradesBuilder = gradesBuilder ?? mockGradeCourses,
       notificationsBuilder =
           notificationsBuilder ??
           (() => mockNotificationReceipts(DateTime.now()));

  final Duration latency;

  /// Kun jadvalini yasaydi; `null` qaytarsa server `500` xatosini taqlid qiladi.
  final Map<String, dynamic>? Function(DateTime date) timetableBuilder;

  /// Talabaning barcha davomat yozuvlari (filtrlash shu yerda qilinadi);
  /// `null` qaytarsa server `500` xatosini taqlid qiladi.
  final List<Map<String, dynamic>>? Function() attendanceBuilder;

  /// Talabaning barcha kurslari (semestr filtri shu yerda qilinadi);
  /// `null` qaytarsa server `500` xatosini taqlid qiladi.
  final List<Map<String, dynamic>>? Function() gradesBuilder;

  /// Talabaning barcha bildirishnomalari (yangilari birinchi). Birinchi
  /// muvaffaqiyatli chaqiruvdan keyin holat (o'qilgan/o'qilmagan) shu yerda
  /// saqlanadi; `null` qaytarsa server `500` xatosini taqlid qiladi.
  final List<Map<String, dynamic>>? Function() notificationsBuilder;
  List<Map<String, dynamic>>? _notifications;

  /// `true` bo'lsa `PATCH .../read/` `500` qaytaradi (xatolikni sinash uchun).
  bool failMarkRead = false;

  /// Shu raqamli sahifa so'ralganda `500` qaytariladi (pagination xatosi uchun).
  int? failNotificationsPage;

  /// `true` bo'lsa `GET .../unread-count/` `500` qaytaradi.
  bool failUnreadCount = false;

  /// Qaysi sahifalar so'ralganini kuzatish (testlar uchun).
  final List<int> notificationPagesRequested = [];

  /// Ro'yxatdan o'tgan qurilmalar (backend `Device`): `fcm_token` bo'yicha
  /// noyob, xuddi backenddagi kabi upsert qilinadi.
  final List<MockDevice> devices = [];

  /// `POST /me/devices/` necha marta chaqirilgani (takroriy so'rovlarni sinash uchun).
  int deviceRegisterCalls = 0;

  /// `true` bo'lsa `POST /me/devices/` `500` qaytaradi.
  bool failDeviceRegister = false;

  final Map<String, _MockAccount> _accounts = {
    'STU2026500': _MockAccount(
      id: '550e8400-e29b-41d4-a716-446655440000',
      loginId: 'STU2026500',
      email: 'javohir@asynex.uz',
      firstName: 'Javohir',
      lastName: 'Tursunov',
      password: 'ValidStudentPassword!2026',
      isActive: true,
    ),
    'STU2026101': _MockAccount(
      id: '550e8400-e29b-41d4-a716-446655440101',
      loginId: 'STU2026101',
      email: 'dilshod@asynex.uz',
      firstName: 'Dilshod',
      lastName: 'Rahimov',
      activationCode: 'K9M4P7X2W8',
      isActive: false,
    ),
  };

  final Map<String, String> _accessTokens = {}; // token -> login_id
  final Map<String, String> _refreshTokens = {}; // token -> login_id
  int _counter = 0;

  /// Access tokenni muddati o'tgandek qiladi (refresh oqimini sinash uchun).
  void expireAccessTokens() => _accessTokens.clear();

  http.Client get client => MockClient(_handle);

  Future<http.Response> _handle(http.Request request) async {
    if (latency > Duration.zero) await Future<void>.delayed(latency);

    final path = request.url.path.replaceFirst(RegExp(r'^.*/api/v1'), '');
    final body = request.body.isEmpty
        ? <String, dynamic>{}
        : jsonDecode(request.body) as Map<String, dynamic>;

    final markRead = RegExp(r'^/me/notifications/([^/]+)/read/$')
        .firstMatch(path);
    if (markRead != null) {
      if (request.method != 'PATCH') {
        return _json(405, {
          'detail': 'Method "${request.method}" not allowed.',
        });
      }
      return _markNotificationRead(request, markRead.group(1)!);
    }

    final deviceMatch = RegExp(r'^/me/devices/([^/]+)/$').firstMatch(path);
    if (deviceMatch != null) {
      if (request.method != 'DELETE') {
        return _json(405, {
          'detail': 'Method "${request.method}" not allowed.',
        });
      }
      return _deactivateDevice(request, deviceMatch.group(1)!);
    }

    switch ('${request.method} $path') {
      case 'POST /accounts/students/activate/':
        return _activate(body);
      case 'POST /auth/login/':
        return _login(body);
      case 'POST /auth/refresh/':
        return _refresh(body);
      case 'POST /auth/logout/':
        return _logout(request, body);
      case 'GET /auth/me/':
        final account = _authorize(request);
        if (account == null) return _unauthorized();
        return _json(200, account.toJson());
      case 'GET /me/timetable/':
        return _timetable(request);
      case 'GET /me/attendance/':
        return _attendance(request);
      case 'GET /me/grades/':
        return _grades(request);
      case 'GET /me/notifications/':
        return _notificationsList(request);
      case 'GET /me/notifications/unread-count/':
        return _unreadCount(request);
      case 'POST /me/devices/':
        return _registerDevice(request, body);
      default:
        return _json(404, {'detail': 'Not found.'});
    }
  }

  http.Response _timetable(http.Request request) {
    if (_authorize(request) == null) return _unauthorized();
    final raw = request.url.queryParameters['date'];
    if (raw == null) {
      return _json(400, {
        'date': [
          "The 'date' query parameter is required (format: YYYY-MM-DD).",
        ],
      });
    }
    final date = RegExp(r'^\d{4}-\d{2}-\d{2}$').hasMatch(raw)
        ? DateTime.tryParse(raw)
        : null;
    if (date == null) {
      return _json(400, {
        'date': ['Invalid date format. Use YYYY-MM-DD.'],
      });
    }
    final body = timetableBuilder(date);
    if (body == null) {
      return _json(500, {'detail': 'A server error occurred.'});
    }
    return _json(200, body);
  }

  /// backend/apps/attendance/views.py `StudentAttendanceHistoryView` xatti-harakati.
  http.Response _attendance(http.Request request) {
    if (_authorize(request) == null) return _unauthorized();
    final params = request.url.queryParameters;
    const forbidden = {'student_id', 'student', 'user_id', 'login_id'};
    if (params.keys.any(forbidden.contains)) {
      return _json(403, {
        'detail':
            'Specifying a student identifier is not permitted. '
            'Students may only view their own attendance history.',
      });
    }

    final parsed = <String, String>{};
    for (final key in const [
      'date',
      'date_from',
      'start_date',
      'date_to',
      'end_date',
    ]) {
      final raw = params[key];
      if (raw == null) continue;
      if (!RegExp(r'^\d{4}-\d{2}-\d{2}$').hasMatch(raw) ||
          DateTime.tryParse(raw) == null) {
        return _json(400, {
          key: [
            'Date has wrong format. Use one of these formats instead: YYYY-MM-DD.',
          ],
        });
      }
      parsed[key] = raw;
    }
    final exact = parsed['date'];
    final from = parsed['date_from'] ?? parsed['start_date'];
    final to = parsed['date_to'] ?? parsed['end_date'];
    if (from != null && to != null && to.compareTo(from) < 0) {
      return _json(400, {
        'date_to': ['End date cannot be earlier than start date.'],
      });
    }

    final all = attendanceBuilder();
    if (all == null) {
      return _json(500, {'detail': 'A server error occurred.'});
    }
    // ISO sanalar (`YYYY-MM-DD`) satr sifatida to'g'ri taqqoslanadi.
    final records = all.where((r) {
      final d = r['lesson_date'] as String;
      if (exact != null && d != exact) return false;
      if (from != null && d.compareTo(from) < 0) return false;
      if (to != null && d.compareTo(to) > 0) return false;
      return true;
    }).toList();

    int countOf(String status) =>
        records.where((r) => r['status'] == status).length;
    return _json(200, {
      'count': records.length,
      'summary': {
        'present': countOf('present'),
        'absent': countOf('absent'),
        'late': countOf('late'),
        'excused': countOf('excused'),
      },
      'records': records,
    });
  }

  /// backend/apps/grading/views.py `StudentOwnGradesView` xatti-harakati.
  http.Response _grades(http.Request request) {
    if (_authorize(request) == null) return _unauthorized();
    final params = request.url.queryParameters;
    const forbidden = {'student_id', 'student', 'user_id', 'login_id'};
    if (params.keys.any(forbidden.contains)) {
      return _json(403, {
        'detail':
            'Specifying a student identifier is not permitted. '
            'Students may only view their own grades.',
      });
    }

    final all = gradesBuilder();
    if (all == null) {
      return _json(500, {'detail': 'A server error occurred.'});
    }

    String? term = params['academic_term'];
    if (term == null) {
      for (final alias in const ['term', 'academic_term_id', 'term_id']) {
        if (params.containsKey(alias)) {
          term = params[alias];
          break;
        }
      }
    }
    if (term != null &&
        term.isNotEmpty &&
        !all.any((c) => c['academic_term_id'] == term)) {
      return _json(400, {
        'academic_term': ['Invalid pk "$term" - object does not exist.'],
      });
    }

    final courses = term == null || term.isEmpty
        ? all
        : all.where((c) => c['academic_term_id'] == term).toList();
    var credits = 0;
    for (final c in courses) {
      final fg = c['final_grade'];
      if (fg is Map && fg['credits_awarded'] is int) {
        credits += fg['credits_awarded'] as int;
      }
    }
    return _json(200, {
      'count': courses.length,
      'total_credits_awarded': credits,
      'gpa': null,
      'courses': courses,
    });
  }

  /// Yangi e'lon chop etilganini taqlid qiladi (ro'yxat boshiga qo'shiladi).
  void addNotification(Map<String, dynamic> receipt) =>
      _notificationState()?.insert(0, {...receipt});

  List<Map<String, dynamic>>? _notificationState() =>
      _notifications ??= notificationsBuilder()?.map((e) => {...e}).toList();

  /// backend/apps/notifications/views.py `StudentNotificationListView`
  /// (DRF `PageNumberPagination`: `page_size` standart 20, maksimal 100).
  http.Response _notificationsList(http.Request request) {
    if (_authorize(request) == null) return _unauthorized();
    final all = _notificationState();
    if (all == null) {
      return _json(500, {'detail': 'A server error occurred.'});
    }
    final params = request.url.queryParameters;
    var pageSize = int.tryParse(params['page_size'] ?? '') ?? 20;
    if (pageSize <= 0) pageSize = 20;
    if (pageSize > 100) pageSize = 100;
    final page = int.tryParse(params['page'] ?? '1');
    final pages = all.isEmpty ? 1 : (all.length / pageSize).ceil();
    if (page == null || page < 1 || page > pages) {
      return _json(404, {'detail': 'Invalid page.'});
    }
    notificationPagesRequested.add(page);
    if (page == failNotificationsPage) {
      return _json(500, {'detail': 'A server error occurred.'});
    }
    final start = (page - 1) * pageSize;
    final end = (start + pageSize).clamp(0, all.length);
    String link(int p) =>
        '${request.url.replace(queryParameters: {'page': '$p', 'page_size': '$pageSize'})}';
    return _json(200, {
      'count': all.length,
      'next': page < pages ? link(page + 1) : null,
      'previous': page > 1 ? link(page - 1) : null,
      'results': all.sublist(start, end),
    });
  }

  http.Response _unreadCount(http.Request request) {
    if (_authorize(request) == null) return _unauthorized();
    final all = _notificationState();
    if (all == null || failUnreadCount) {
      return _json(500, {'detail': 'A server error occurred.'});
    }
    return _json(200, {
      'unread_count': all.where((n) => n['is_read'] != true).length,
    });
  }

  http.Response _markNotificationRead(http.Request request, String id) {
    if (_authorize(request) == null) return _unauthorized();
    final all = _notificationState();
    if (all == null || failMarkRead) {
      return _json(500, {'detail': 'A server error occurred.'});
    }
    for (final n in all) {
      if (n['id'] == id) {
        if (n['is_read'] != true) {
          n['is_read'] = true;
          n['read_at'] = DateTime.now().toUtc().toIso8601String();
        }
        return _json(200, n);
      }
    }
    return _json(404, {
      'detail': 'No NotificationReceipt matches the given query.',
    });
  }

  /// backend/apps/notifications/views.py `UserDeviceRegisterView`:
  /// yangi token → `201`, mavjud token → `200` (qayta faollashtiriladi va
  /// joriy foydalanuvchiga biriktiriladi). Javobda `fcm_token` yo'q.
  http.Response _registerDevice(
    http.Request request,
    Map<String, dynamic> body,
  ) {
    final account = _authorize(request);
    if (account == null) return _unauthorized();
    deviceRegisterCalls++;
    if (failDeviceRegister) {
      return _json(500, {'detail': 'A server error occurred.'});
    }
    final token = (body['fcm_token'] as String? ?? '').trim();
    final platform = (body['platform'] as String? ?? '').trim().toLowerCase();
    final errors = <String, dynamic>{
      if (token.isEmpty) 'fcm_token': ['This field may not be blank.'],
      if (platform != 'android' && platform != 'ios')
        'platform': ['"$platform" is not a valid choice.'],
    };
    if (errors.isNotEmpty) return _json(400, errors);

    for (final d in devices) {
      if (d.fcmToken == token) {
        d
          ..userId = account.id
          ..platform = platform
          ..isActive = true;
        return _json(200, d.toJson());
      }
    }
    final device = MockDevice(
      id: 'dev-${devices.length + 1}',
      userId: account.id,
      fcmToken: token,
      platform: platform,
    );
    devices.add(device);
    return _json(201, device.toJson());
  }

  /// `UserDeviceDeactivateView`: o'ziniki bo'lsa `204`, boshqaniki `403`.
  http.Response _deactivateDevice(http.Request request, String id) {
    final account = _authorize(request);
    if (account == null) return _unauthorized();
    for (final d in devices) {
      if (d.id == id) {
        if (d.userId != account.id) {
          return _json(403, {
            'detail': 'You do not have permission to deactivate this device.',
          });
        }
        d.isActive = false;
        return http.Response('', 204);
      }
    }
    return _json(404, {'detail': 'No Device matches the given query.'});
  }

  http.Response _activate(Map<String, dynamic> body) {
    final loginId = (body['login_id'] as String? ?? '').trim();
    final code = (body['activation_code'] as String? ?? '').trim();
    final password = body['new_password'] as String? ?? '';
    final account = _accounts[loginId];

    if (account == null || account.activationCode == null) {
      return _json(400, {'detail': 'Invalid login ID or activation code.'});
    }
    if (account.activationUsed) {
      return _json(400, {
        'detail': 'This activation code has already been used.',
      });
    }
    if (account.activationCode != code) {
      return _json(400, {'detail': 'Invalid login ID or activation code.'});
    }
    if (password.length < 8) {
      return _json(400, {
        'new_password': [
          'This password is too short. It must contain at least 8 characters.',
        ],
      });
    }

    account
      ..password = password
      ..isActive = true
      ..activationUsed = true;
    return _json(200, {
      'status': 'activated',
      'message': 'Student account has been successfully activated.',
      'login_id': account.loginId,
      'is_active': true,
    });
  }

  http.Response _login(Map<String, dynamic> body) {
    final account = _accounts[(body['login_id'] as String? ?? '').trim()];
    if (account == null || account.password != body['password']) {
      return _json(401, {
        'detail': 'No active account found with the given credentials',
      });
    }
    if (!account.isActive) {
      return _json(401, {
        'detail': 'User account is inactive or not yet activated.',
        'code': 'inactive_account',
      });
    }
    return _json(200, {
      ..._issueTokens(account.loginId),
      'user': account.toJson(),
    });
  }

  http.Response _refresh(Map<String, dynamic> body) {
    final loginId = _refreshTokens.remove(body['refresh']);
    if (loginId == null) {
      return _json(401, {
        'detail': 'Token is blacklisted',
        'code': 'token_not_valid',
      });
    }
    return _json(200, _issueTokens(loginId));
  }

  http.Response _logout(http.Request request, Map<String, dynamic> body) {
    final account = _authorize(request);
    if (account == null) return _unauthorized();
    if (_refreshTokens.remove(body['refresh']) == null) {
      return _json(400, {
        'refresh': ['Token is invalid or already blacklisted.'],
      });
    }
    return _json(200, {
      'status': 'logged_out',
      'message': 'Successfully logged out.',
    });
  }

  Map<String, String> _issueTokens(String loginId) {
    _counter++;
    final access = 'mock-access-$_counter';
    final refresh = 'mock-refresh-$_counter';
    _accessTokens[access] = loginId;
    _refreshTokens[refresh] = loginId;
    return {'access': access, 'refresh': refresh};
  }

  _MockAccount? _authorize(http.Request request) {
    final header = request.headers['Authorization'] ?? '';
    if (!header.startsWith('Bearer ')) return null;
    final loginId = _accessTokens[header.substring(7)];
    return loginId == null ? null : _accounts[loginId];
  }

  http.Response _unauthorized() => _json(401, {
    'detail': 'Given token not valid for any token type',
    'code': 'token_not_valid',
  });

  http.Response _json(int status, Map<String, dynamic> body) => http.Response(
    jsonEncode(body),
    status,
    headers: {'content-type': 'application/json; charset=utf-8'},
  );
}

/// Mock backenddagi qurilma yozuvi (backend `Device` modeliga mos).
class MockDevice {
  MockDevice({
    required this.id,
    required this.userId,
    required this.fcmToken,
    required this.platform,
  });

  final String id;
  String userId;
  final String fcmToken;
  String platform;
  bool isActive = true;

  /// `DeviceResponseSerializer` — `fcm_token` hech qachon qaytarilmaydi.
  Map<String, dynamic> toJson() => {
    'id': id,
    'platform': platform,
    'is_active': isActive,
    'created_at': '2026-12-01T08:00:00Z',
    'updated_at': '2026-12-01T08:00:00Z',
  };
}

class _MockAccount {
  _MockAccount({
    required this.id,
    required this.loginId,
    required this.email,
    required this.firstName,
    required this.lastName,
    required this.isActive,
    this.password,
    this.activationCode,
  });

  final String id;
  final String loginId;
  final String email;
  final String firstName;
  final String lastName;
  final String? activationCode;
  String? password;
  bool isActive;
  bool activationUsed = false;

  Map<String, dynamic> toJson() => {
    'id': id,
    'login_id': loginId,
    'email': email,
    'first_name': firstName,
    'last_name': lastName,
    'user_type': 'student',
    'is_active': isActive,
    'is_staff': false,
    'last_login': DateTime.now().toIso8601String(),
    'created_at': '2026-11-14T09:00:00+05:00',
  };
}
