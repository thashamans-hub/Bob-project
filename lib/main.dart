import 'package:flutter/material.dart';
import 'dart:async';
import 'package:shared_preferences/shared_preferences.dart';
import '../services/network_service.dart';

void main() {
  runApp(const BobApp());
}

class BobApp extends StatelessWidget {
  const BobApp({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Bob JARVIS',
      theme: ThemeData.dark().copyWith(
        primaryColor: Colors.amber,
        scaffoldBackgroundColor: const Color(0x120C0A09),
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0x1E1B18),
          foregroundColor: Colors.white,
          elevation: 0,
        ),
        textTheme: const TextTheme(
          bodyLarge: TextStyle(color: Colors.white70),
          bodyMedium: TextStyle(color: Colors.white54),
        ),
      ),
      home: const LoginScreen(),
    );
  }
}

class Message {
  final String speaker;
  final String text;
  
  Message({required this.speaker, required this.text});
}

class LoginScreen extends StatefulWidget {
  const LoginScreen({Key? key}) : super(key: key);

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final TextEditingController _ipController = TextEditingController(text: '100.64.0.1');
  final TextEditingController _portController = TextEditingController(text: '8000');
  final TextEditingController _pinController = TextEditingController(text: '');
  
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Text(
                'Bob JARVIS',
                style: TextStyle(
                  fontSize: 32,
                  fontWeight: FontWeight.bold,
                  color: Colors.amber,
                ),
              ),
              const SizedBox(height: 32),
              TextField(
                controller: _ipController,
                decoration: const InputDecoration(
                  labelText: 'Tailscale IP (100.x.y.z)',
                  border: OutlineInputBorder(),
                ),
                style: const TextStyle(fontSize: 16),
              ),
              const SizedBox(height: 16),
              TextField(
                controller: _portController,
                decoration: const InputDecoration(
                  labelText: 'Port',
                  border: OutlineInputBorder(),
                ),
                keyboardType: TextInputType.number,
                style: const TextStyle(fontSize: 16),
              ),
              const SizedBox(height: 16),
              TextField(
                controller: _pinController,
                obscureText: true,
                decoration: const InputDecoration(
                  labelText: 'PIN (8 chars)',
                  border: OutlineInputBorder(),
                ),
                style: const TextStyle(fontSize: 16),
              ),
              const SizedBox(height: 32),
              ElevatedButton(
                onPressed: () {
                  final host = _ipController.text.trim();
                  final port = int.tryParse(_portController.text.trim()) ?? 8000;
                  final pin = _pinController.text.trim();

                  BobNetworkService().login(host, port, pin).then((success) {
                    if (!mounted) return;
                    
                    if (success) {
                      Navigator.pushReplacement(
                        context,
                        MaterialPageRoute(builder: (_) => const ChatScreen()),
                      );
                    } else {
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(content: Text('Login failed')),
                      );
                    }
                  });
                },
                child: const Text('CONNECT'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.amber,
                  foregroundColor: Colors.black,
                  padding: const EdgeInsets.symmetric(horizontal: 48, vertical: 16),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  void dispose() {
    _ipController.dispose();
    _portController.dispose();
    _pinController.dispose();
    super.dispose();
  }
}

class ChatScreen extends StatefulWidget {
  const ChatScreen({Key? key}) : super(key: key);

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

class _ChatScreenState extends State<ChatScreen> {
  final TextEditingController _textController = TextEditingController();
  late BobNetworkService service;
  StreamSubscription<Map<String, dynamic>>? _wsSubscription;
  final List<Message> _messages = <Message>[];
  bool _connected = false;

  @override
  void initState() {
    super.initState();
    service = BobNetworkService();
    _connectToServer();
  }

  Future<void> _connectToServer() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final host = prefs.getString('host');
      final port = prefs.getInt('port');
      final token = prefs.getString('token');

      if (host == null || port == null || token == null) {
        throw Exception('Login credentials not found');
      }

      await service.connectWebSocket();
      
      // Subscribe to WebSocket stream
      _wsSubscription = service.connectWebSocket().listen(_onReceiveMessage);
      
      setState(() => _connected = true);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Connection error: ${e.toString()}')),
      );
    }
  }

  void _onReceiveMessage(Map<String, dynamic> data) {
    final speaker = data['speaker'] ?? 'jarvis';
    final text = data['text'] ?? '';
    
    if (mounted) {
      setState(() {
        _messages.add(Message(speaker: speaker, text: text));
      });
    }
  }

  Future<void> _sendMessage() async {
    final text = _textController.text.trim();
    if (text.isEmpty || !_connected) return;

    // Add user message to list
    setState(() {
      _messages.add(Message(speaker: 'you', text: text));
    });

    try {
      final response = await service.sendCommand(text);
      
      if (!mounted) return;

      setState(() {
        _messages.add(Message(speaker: 'jarvis', text: response));
      });

      _textController.clear();
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: ${e.toString()}')),
      );
    }
  }

  Future<void> _wakeUp() async {
    try {
      await service.sendWake();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('WAKE sent!')),
        );
      }
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: ${e.toString()}')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Bob JARVIS'),
        actions: [
          IconButton(
            icon: Icon(_connected ? Icons.bluetooth_connected : Icons.bluetooth_disabled),
            onPressed: _wakeUp,
            tooltip: 'WAKE',
          ),
        ],
      ),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              padding: const EdgeInsets.all(8),
              itemCount: _messages.length,
              itemBuilder: (context, index) {
                final message = _messages[index];
                return ListTile(
                  title: Text(
                    '${message.speaker == 'you' ? 'You:' : message.speaker == 'jarvis' ? 'Jarvis:' : ''} ${message.text}',
                    style: TextStyle(
                      color: message.speaker == 'you' 
                          ? Colors.blue 
                          : (message.speaker == 'jarvis' ? Colors.amber : Colors.white),
                    ),
                  ),
                );
              },
            ),
          ),
          Padding(
            padding: const EdgeInsets.all(8.0),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _textController,
                    decoration: InputDecoration(
                      hintText: 'Type a command...',
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(20),
                      ),
                      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    ),
                    style: const TextStyle(fontSize: 16),
                    onSubmitted: (_) => _sendMessage(),
                  ),
                ),
                const SizedBox(width: 8),
                ElevatedButton(
                  onPressed: _sendMessage,
                  child: const Text('SEND'),
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.amber,
                    foregroundColor: Colors.black,
                    padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  @override
  void dispose() {
    _textController.dispose();
    _wsSubscription?.cancel();
    super.dispose();
  }
}
