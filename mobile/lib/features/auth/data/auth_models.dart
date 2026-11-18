/// `AuthenticatedUserSerializer` ga mos foydalanuvchi modeli
/// (`POST /auth/login/` ichidagi `user` va `GET /auth/me/`).
class AuthUser {
  const AuthUser({
    required this.id,
    required this.loginId,
    required this.email,
    required this.firstName,
    required this.lastName,
    required this.userType,
    required this.isActive,
    required this.isStaff,
    this.lastLogin,
    this.createdAt,
  });

  final String id;
  final String loginId;
  final String? email;
  final String firstName;
  final String lastName;
  final String userType;
  final bool isActive;
  final bool isStaff;
  final DateTime? lastLogin;
  final DateTime? createdAt;

  bool get isStudent => userType == 'student';

  String get fullName {
    final name = '$firstName $lastName'.trim();
    return name.isEmpty ? loginId : name;
  }

  factory AuthUser.fromJson(Map<String, dynamic> json) => AuthUser(
    id: json['id'].toString(),
    loginId: json['login_id'] as String,
    email: json['email'] as String?,
    firstName: (json['first_name'] as String?) ?? '',
    lastName: (json['last_name'] as String?) ?? '',
    userType: json['user_type'] as String,
    isActive: (json['is_active'] as bool?) ?? false,
    isStaff: (json['is_staff'] as bool?) ?? false,
    lastLogin: _parseDate(json['last_login']),
    createdAt: _parseDate(json['created_at']),
  );

  static DateTime? _parseDate(Object? value) =>
      value is String ? DateTime.tryParse(value) : null;
}

/// JWT juftligi (`access` + `refresh`).
class AuthTokens {
  const AuthTokens({required this.access, required this.refresh});

  final String access;
  final String refresh;

  AuthTokens copyWith({String? access, String? refresh}) => AuthTokens(
    access: access ?? this.access,
    refresh: refresh ?? this.refresh,
  );

  factory AuthTokens.fromJson(Map<String, dynamic> json) => AuthTokens(
    access: json['access'] as String,
    refresh: json['refresh'] as String,
  );
}

/// `POST /auth/login/` javobi.
class LoginResult {
  const LoginResult({required this.tokens, required this.user});

  final AuthTokens tokens;
  final AuthUser user;

  factory LoginResult.fromJson(Map<String, dynamic> json) => LoginResult(
    tokens: AuthTokens.fromJson(json),
    user: AuthUser.fromJson(json['user'] as Map<String, dynamic>),
  );
}

/// `POST /accounts/students/activate/` javobi.
class ActivationResult {
  const ActivationResult({
    required this.status,
    required this.message,
    required this.loginId,
    required this.isActive,
  });

  final String status;
  final String message;
  final String loginId;
  final bool isActive;

  factory ActivationResult.fromJson(Map<String, dynamic> json) =>
      ActivationResult(
        status: json['status'] as String,
        message: json['message'] as String,
        loginId: json['login_id'] as String,
        isActive: (json['is_active'] as bool?) ?? false,
      );
}
