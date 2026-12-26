import 'dart:io';

import 'package:crypto/crypto.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';

import 'ar_experience.dart';

class ArDownloadException implements Exception {
  const ArDownloadException();
}

/// Keeps downloaded monuments on the phone. A package is used only when every
/// file matches its published size and SHA-256 checksum.
class ArPackageStore {
  ArPackageStore({http.Client? client, Future<Directory> Function()? root})
    : _client = client ?? http.Client(),
      _root = root ?? getApplicationSupportDirectory;

  final http.Client _client;
  final Future<Directory> Function() _root;

  Future<Directory> _folder(ArExperience e) async => Directory(
    '${(await _root()).path}${Platform.pathSeparator}ar'
    '${Platform.pathSeparator}${e.id}-v${e.version}',
  );

  File _file(Directory folder, String name) =>
      File('${folder.path}${Platform.pathSeparator}$name');

  /// Where the files are, or null when the package still has to be downloaded.
  Future<String?> ready(ArExperience e) async {
    if (e.bundled) return e.location;
    final folder = await _folder(e);
    for (final f in e.files) {
      final file = _file(folder, f.name);
      if (!await file.exists() || await file.length() != f.bytes) return null;
    }
    return folder.path;
  }

  Future<String> fetch(
    ArExperience e, {
    void Function(double progress)? onProgress,
  }) async {
    final existing = await ready(e);
    if (existing != null) return existing;
    final folder = await _folder(e);
    final part = Directory('${folder.path}.part');
    if (await part.exists()) await part.delete(recursive: true);
    await part.create(recursive: true);
    try {
      var received = 0;
      for (final f in e.files) {
        final response = await _client
            .send(http.Request('GET', Uri.parse('${e.location}/${f.name}')))
            .timeout(const Duration(seconds: 20));
        if (response.statusCode != 200) throw const ArDownloadException();
        final sink = _file(part, f.name).openWrite();
        var size = 0;
        try {
          await for (final chunk in response.stream.timeout(
            const Duration(seconds: 20),
          )) {
            size += chunk.length;
            if (size > f.bytes) throw const ArDownloadException();
            sink.add(chunk);
            received += chunk.length;
            onProgress?.call(received / e.downloadBytes);
          }
        } finally {
          await sink.close();
        }
        final digest = await sha256.bind(_file(part, f.name).openRead()).first;
        if (size != f.bytes || digest.toString() != f.sha256) {
          throw const ArDownloadException();
        }
      }
      if (await folder.exists()) await folder.delete(recursive: true);
      await part.rename(folder.path);
      await _removeOldVersions(e, folder);
      return folder.path;
    } catch (_) {
      if (await part.exists()) await part.delete(recursive: true);
      throw const ArDownloadException();
    }
  }

  Future<void> _removeOldVersions(ArExperience e, Directory keep) async {
    final old = RegExp('^${RegExp.escape(e.id)}-v\\d+\$');
    await for (final entry in keep.parent.list()) {
      final name = entry.path.split(Platform.pathSeparator).last;
      if (entry is Directory && entry.path != keep.path && old.hasMatch(name)) {
        await entry.delete(recursive: true);
      }
    }
  }
}
