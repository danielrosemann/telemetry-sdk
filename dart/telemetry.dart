import 'dart:convert';
import 'dart:io';

const _forbidden = [
  'password', 'api_key', 'token', 'secret', 'prompt', 'content',
  'ip', 'hostname', 'username', 'email', 'path', 'url',
];

Map<String, Object?> _clean(Map<String, Object?> props) {
  final out = <String, Object?>{};
  props.forEach((key, value) {
    if (_forbidden.any((bad) => key.toLowerCase().contains(bad))) return;
    if (value is num || value is bool) out[key] = value;
    if (value is String && value.length <= 40 && !value.contains(' ')) {
      out[key] = value;
    }
  });
  return out;
}

class Telemetry {
  Telemetry({required this.app, required this.version, this.endpoint, this.optIn = false});

  final String app;
  final String version;
  final String? endpoint;
  final bool optIn;
  final List<Map<String, Object?>> queue = [];

  bool event(String name, [Map<String, Object?> props = const {}]) {
    if (!optIn) return false;
    queue.add({
      'app': app,
      'version': version,
      'os': Platform.operatingSystem,
      'event': name.length > 60 ? name.substring(0, 60) : name,
      'props': _clean(props),
      'ts': DateTime.now().millisecondsSinceEpoch ~/ 1000,
    });
    return true;
  }

  bool connection(String qualityBucket, String latencyBucket, bool dropped) {
    return event('connection', {
      'quality_bucket': qualityBucket,
      'latency_bucket': latencyBucket,
      'dropped': dropped,
    });
  }

  Future<int> flush() async {
    if (!optIn || endpoint == null || queue.isEmpty) return 0;
    final client = HttpClient();
    final request = await client.postUrl(Uri.parse(endpoint!));
    request.headers.contentType = ContentType.json;
    request.write(jsonEncode({'events': queue}));
    final response = await request.close();
    final sent = queue.length;
    queue.clear();
    client.close();
    return response.statusCode < 300 ? sent : 0;
  }
}
