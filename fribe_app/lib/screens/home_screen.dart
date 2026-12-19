import 'package:dio/dio.dart';
import 'package:material_ui/material_ui.dart';

import '../services/auth_service.dart';

class HomeScreen extends StatefulWidget {
  final AuthService authService;

  const HomeScreen({super.key, required this.authService});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final _emailController = TextEditingController(text: 'admin@fribe.com');

  final _passwordController = TextEditingController();

  Map<String, dynamic>? _user;

  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();

    widget.authService.addListener(_onSessionInvalidated);

    _restoreSession();
  }

  void _onSessionInvalidated() {
    if (!mounted || !widget.authService.sessionInvalidated) {
      return;
    }

    setState(() {
      _user = null;
      _error = 'Sua sessão expirou ou foi revogada. Faça login novamente.';
    });
  }

  Future<void> _restoreSession() async {
    try {
      final user = await widget.authService.restoreSession();

      if (!mounted) return;

      setState(() {
        _user = user;

        if (user == null && widget.authService.sessionInvalidated) {
          _error = 'Sua sessão expirou ou foi revogada. Faça login novamente.';
        } else {
          _error = null;
        }
      });
    } catch (error) {
      if (!mounted) return;

      setState(() {
        _error = 'Não foi possível conectar à API: $error';
      });
    } finally {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  Future<void> _login() async {
    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      final user = await widget.authService.login(
        _emailController.text.trim(),
        _passwordController.text,
      );

      if (!mounted) return;

      setState(() {
        _user = user;
        _passwordController.clear();
      });
    } catch (error) {
      if (!mounted) return;

      setState(() {
        _error = _getErrorMessage(error);
      });
    } finally {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  Future<void> _logout() async {
    setState(() {
      _loading = true;
      _error = null;
    });

    try {
      await widget.authService.logout();

      if (!mounted) return;

      setState(() {
        _user = null;
      });
    } catch (error) {
      if (!mounted) return;

      setState(() {
        _error = _getErrorMessage(error);
      });
    } finally {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  String _getErrorMessage(Object error) {
    if (error is DioException) {
      final status = error.response?.statusCode;
      final data = error.response?.data;

      if (status == 401) {
        return 'Sua sessão expirou ou foi revogada. Faça login novamente.';
      }

      if (status == 403) {
        return 'Requisição bloqueada: verifique o CSRF e o Origin.';
      }

      if (status == 409) {
        return 'Limite de sessões simultâneas atingido.';
      }

      if (data is Map && data['detail'] != null) {
        return data['detail'].toString();
      }

      return 'Erro HTTP ${status ?? 'desconhecido'}: ${error.message}';
    }

    return error.toString();
  }

  @override
  void dispose() {
    widget.authService.removeListener(_onSessionInvalidated);

    _emailController.dispose();
    _passwordController.dispose();

    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Fribe App - Teste de Sessão'),
        centerTitle: true,
      ),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 500),
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: _loading
                ? const CircularProgressIndicator()
                : _user == null
                ? _buildLogin()
                : _buildAuthenticated(),
          ),
        ),
      ),
    );
  }

  Widget _buildLogin() {
    return Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const Icon(Icons.lock_outline, size: 64),
        const SizedBox(height: 24),
        const Text(
          'Entrar no Fribe',
          textAlign: TextAlign.center,
          style: TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 24),
        TextField(
          controller: _emailController,
          keyboardType: TextInputType.emailAddress,
          decoration: const InputDecoration(
            labelText: 'Email',
            border: OutlineInputBorder(),
          ),
        ),
        const SizedBox(height: 16),
        TextField(
          controller: _passwordController,
          obscureText: true,
          decoration: const InputDecoration(
            labelText: 'Senha',
            border: OutlineInputBorder(),
          ),
          onSubmitted: (_) => _login(),
        ),
        const SizedBox(height: 20),
        if (_error != null) ...[
          Text(_error!, style: const TextStyle(color: Colors.red)),
          const SizedBox(height: 12),
        ],
        FilledButton(onPressed: _login, child: const Text('Entrar')),
      ],
    );
  }

  Widget _buildAuthenticated() {
    final user = _user!;

    return Column(
      mainAxisSize: MainAxisSize.min,
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        const Icon(Icons.check_circle_outline, color: Colors.green, size: 64),
        const SizedBox(height: 16),
        const Text(
          'Autenticado com sucesso!',
          textAlign: TextAlign.center,
          style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold),
        ),
        const SizedBox(height: 24),
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('ID: ${user['id']}'),
                const SizedBox(height: 8),
                Text('Nome: ${user['name']}'),
                const SizedBox(height: 8),
                Text('Email: ${user['email']}'),
                const SizedBox(height: 8),
                Text('Perfil: ${user['role']?['name']}'),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),
        if (_error != null) ...[
          Text(_error!, style: const TextStyle(color: Colors.red)),
          const SizedBox(height: 12),
        ],
        OutlinedButton(
          onPressed: () async {
            setState(() => _loading = true);

            try {
              final user = await widget.authService.getCurrentUser();

              if (mounted) {
                setState(() {
                  _user = user;
                  _error = null;
                });
              }
            } catch (error) {
              if (mounted) {
                setState(() {
                  _error = _getErrorMessage(error);
                });
              }
            } finally {
              if (mounted) {
                setState(() => _loading = false);
              }
            }
          },
          child: const Text('Consultar /me novamente'),
        ),
        const SizedBox(height: 8),
        FilledButton.tonal(onPressed: _logout, child: const Text('Sair')),
      ],
    );
  }
}
