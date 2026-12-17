import 'package:flutter/material.dart';

import '../../../core/network/api_exception.dart';
import '../application/auth_controller.dart';
import 'activation_screen.dart';
import 'widgets/auth_widgets.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _formKey = GlobalKey<FormState>();
  final _loginId = TextEditingController();
  final _password = TextEditingController();

  bool _loading = false;
  String? _error;
  Map<String, List<String>> _fieldErrors = const {};

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    final message = AuthScope.read(context).takeSessionMessage();
    if (message != null) _error = message;
  }

  @override
  void dispose() {
    _loginId.dispose();
    _password.dispose();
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
      await AuthScope.read(context).login(_loginId.text, _password.text);
      // Muvaffaqiyatli bo'lsa AsynexApp avtomatik Dashboardga o'tadi.
    } on ApiException catch (e) {
      if (!mounted) return;
      setState(() {
        _error = _friendlyLoginError(e);
        _fieldErrors = e.fieldErrors;
      });
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  String _friendlyLoginError(ApiException e) {
    if (e.statusCode == 401) {
      if (e.message.contains('inactive')) {
        return "Akkaunt hali faollashtirilmagan. Avval \"Akkauntni faollashtirish\" bo'limidan foydalaning.";
      }
      return "Login ID yoki parol noto'g'ri.";
    }
    if (e.statusCode == 429) {
      return "Juda ko'p urinish. 1 daqiqadan so'ng qayta urinib ko'ring.";
    }
    return e.message;
  }

  Future<void> _openActivation() async {
    final activatedLoginId = await Navigator.of(
      context,
    ).push<String>(MaterialPageRoute(builder: (_) => const ActivationScreen()));
    if (activatedLoginId == null || !mounted) return;
    setState(() {
      _loginId.text = activatedLoginId;
      _password.clear();
      _error = null;
    });
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text(
          'Akkaunt faollashtirildi. Endi yangi parol bilan kiring.',
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return AuthScaffold(
      title: 'Tizimga kirish',
      subtitle: 'Talaba login ID va parolingizni kiriting.',
      child: AutofillGroup(
        child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (_error != null) ErrorBanner(_error!),
              TextFormField(
                key: const Key('login-id-field'),
                controller: _loginId,
                textInputAction: TextInputAction.next,
                autofillHints: const [AutofillHints.username],
                textCapitalization: TextCapitalization.characters,
                decoration: InputDecoration(
                  labelText: 'Login ID',
                  hintText: 'STU2026500',
                  prefixIcon: const Icon(Icons.badge_outlined),
                  errorText: _fieldErrors['login_id']?.first,
                ),
                validator: (v) => (v == null || v.trim().isEmpty)
                    ? 'Login ID kiriting'
                    : null,
              ),
              const SizedBox(height: 16),
              PasswordField(
                key: const Key('password-field'),
                controller: _password,
                label: 'Parol',
                errorText: _fieldErrors['password']?.first,
                autofillHints: const [AutofillHints.password],
                textInputAction: TextInputAction.done,
                onSubmitted: (_) => _submit(),
                validator: (v) =>
                    (v == null || v.isEmpty) ? 'Parol kiriting' : null,
              ),
              const SizedBox(height: 24),
              LoadingButton(
                key: const Key('login-button'),
                label: 'Kirish',
                loading: _loading,
                onPressed: _submit,
              ),
              const SizedBox(height: 16),
              TextButton(
                key: const Key('open-activation-button'),
                onPressed: _loading ? null : _openActivation,
                child: const Text('Akkauntni faollashtirish'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
