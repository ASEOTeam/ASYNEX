import 'package:flutter/material.dart';

import '../../../core/network/api_exception.dart';
import '../application/auth_controller.dart';
import 'widgets/auth_widgets.dart';

/// IT bo'limidan olingan bir martalik kod bilan akkauntni faollashtirish.
/// Muvaffaqiyatli bo'lsa `login_id` ni qaytarib, Login ekraniga qaytadi.
class ActivationScreen extends StatefulWidget {
  const ActivationScreen({super.key});

  @override
  State<ActivationScreen> createState() => _ActivationScreenState();
}

class _ActivationScreenState extends State<ActivationScreen> {
  final _formKey = GlobalKey<FormState>();
  final _loginId = TextEditingController();
  final _code = TextEditingController();
  final _password = TextEditingController();
  final _confirm = TextEditingController();

  bool _loading = false;
  String? _error;
  Map<String, List<String>> _fieldErrors = const {};

  static const _minPasswordLength = 8;

  @override
  void dispose() {
    _loginId.dispose();
    _code.dispose();
    _password.dispose();
    _confirm.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    FocusScope.of(context).unfocus();
    setState(() {
      _error = null;
      _fieldErrors = const {};
    });
    if (!_formKey.currentState!.validate()) return;

    setState(() => _loading = true);
    try {
      final result = await AuthScope.read(context).activate(
        loginId: _loginId.text,
        activationCode: _code.text,
        newPassword: _password.text,
      );
      if (!mounted) return;
      Navigator.of(context).pop(result.loginId);
    } on ApiException catch (e) {
      if (!mounted) return;
      setState(() {
        _fieldErrors = e.fieldErrors;
        // Maydon xatolari maydon ostida ko'rsatiladi; umumiy xato — bannerda.
        _error = e.fieldErrors.isEmpty ? _translate(e.message) : null;
      });
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  /// Backend `detail` xabarlarini (docs/API_CONTRACTS.md 2.3) o'zbekchaga o'giradi.
  String _translate(String message) {
    const known = {
      'Invalid login ID or activation code.':
          "Login ID yoki aktivatsiya kodi noto'g'ri.",
      'This activation code has expired.': "Aktivatsiya kodining muddati o'tgan. IT bo'limidan yangi kod so'rang.",
      'Activation code is locked due to too many failed attempts.': "Ko'p marta xato kiritilgani uchun kod bloklandi. IT bo'limiga murojaat qiling.",
      'This activation code has already been used.':
          'Bu kod allaqachon ishlatilgan. Login ekranidan kiring.',
    };
    return known[message] ?? message;
  }

  @override
  Widget build(BuildContext context) {
    return AuthScaffold(
      showBack: true,
      title: 'Akkauntni faollashtirish',
      subtitle: "IT bo'limidan olgan login ID va bir martalik kodni kiriting, so'ng yangi parol o'rnating.",
      child: Form(
        key: _formKey,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (_error != null) ErrorBanner(_error!),
            TextFormField(
              key: const Key('activation-login-id-field'),
              controller: _loginId,
              textInputAction: TextInputAction.next,
              textCapitalization: TextCapitalization.characters,
              decoration: InputDecoration(
                labelText: 'Login ID',
                hintText: 'STU2026101',
                prefixIcon: const Icon(Icons.badge_outlined),
                errorText: _fieldErrors['login_id']?.first,
              ),
              validator: (v) =>
                  (v == null || v.trim().isEmpty) ? 'Login ID kiriting' : null,
            ),
            const SizedBox(height: 16),
            TextFormField(
              key: const Key('activation-code-field'),
              controller: _code,
              textInputAction: TextInputAction.next,
              textCapitalization: TextCapitalization.characters,
              decoration: InputDecoration(
                labelText: 'Aktivatsiya kodi',
                prefixIcon: const Icon(Icons.key_outlined),
                errorText: _fieldErrors['activation_code']?.first,
              ),
              validator: (v) => (v == null || v.trim().isEmpty)
                  ? 'Aktivatsiya kodini kiriting'
                  : null,
            ),
            const SizedBox(height: 16),
            PasswordField(
              key: const Key('activation-password-field'),
              controller: _password,
              label: 'Yangi parol',
              errorText: _fieldErrors['new_password']?.join('\n'),
              textInputAction: TextInputAction.next,
              autofillHints: const [AutofillHints.newPassword],
              validator: (v) => (v == null || v.length < _minPasswordLength)
                  ? 'Parol kamida $_minPasswordLength ta belgidan iborat bo\'lsin'
                  : null,
            ),
            const SizedBox(height: 16),
            PasswordField(
              key: const Key('activation-confirm-field'),
              controller: _confirm,
              label: 'Parolni tasdiqlang',
              textInputAction: TextInputAction.done,
              onSubmitted: (_) => _submit(),
              validator: (v) =>
                  v != _password.text ? 'Parollar mos kelmadi' : null,
            ),
            const SizedBox(height: 24),
            LoadingButton(
              key: const Key('activate-button'),
              label: 'Faollashtirish',
              loading: _loading,
              onPressed: _submit,
            ),
          ],
        ),
      ),
    );
  }
}
