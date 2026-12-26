import 'dart:convert';
import 'dart:math';
import 'dart:typed_data';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'journal_entry.dart';

/// Local-first journal cache, isolated per authenticated user or demo role.
/// Remote sync uses Supabase when the migration and private bucket are installed.
class JournalRepository {
  JournalRepository._();
  static final instance = JournalRepository._();
  SupabaseClient get _client => Supabase.instance.client;
  String get _userId => _client.auth.currentUser?.id ?? 'demo:tourist';
  String get _cacheKey => 'tourathi.journal.v2.${_userId.replaceAll(':', '_')}';
  String _likesKey(String id) => 'tourathi.journal.likes.$id';
  String _commentsKey(String id) => 'tourathi.journal.comments.$id';

  /// Likes or unlikes an entry and returns the new state. When signed in it
  /// throws if the server did not accept the change, and nothing is stored.
  Future<bool> toggleLike(String entryId) async {
    final prefs = await SharedPreferences.getInstance();
    final key = _likesKey(entryId);
    final ids = prefs.getStringList(key) ?? <String>[];
    final wasLiked = ids.contains(_userId);
    if (_client.auth.currentUser != null) {
      final likes = _client.from('travel_journal_likes');
      if (wasLiked) {
        await likes.delete().eq('entry_id', entryId).eq('user_id', _userId);
      } else {
        await likes.upsert({
          'entry_id': entryId,
          'user_id': _userId,
        }, onConflict: 'entry_id,user_id');
      }
    }
    wasLiked ? ids.remove(_userId) : ids.add(_userId);
    await prefs.setStringList(key, ids);
    return !wasLiked;
  }

  /// Which of [entryIds] this user has liked, from this device's record.
  Future<Set<String>> likedAmong(Iterable<String> entryIds) async {
    final prefs = await SharedPreferences.getInstance();
    return {
      for (final id in entryIds)
        if (prefs.getStringList(_likesKey(id))?.contains(_userId) ?? false) id,
    };
  }

  Future<int> likeCount(String entryId) async {
    if (_client.auth.currentUser != null) {
      try {
        final rows = await _client
            .from('travel_journal_likes')
            .select('user_id')
            .eq('entry_id', entryId);
        return (rows as List).length;
      } catch (_) {}
    }
    return (await SharedPreferences.getInstance())
            .getStringList(_likesKey(entryId))
            ?.length ??
        0;
  }

  Future<List<String>> comments(String entryId) async {
    if (_client.auth.currentUser != null) {
      try {
        final rows = await _client
            .from('travel_journal_comments')
            .select('body')
            .eq('entry_id', entryId)
            .order('created_at');
        return (rows as List)
            .whereType<Map<String, dynamic>>()
            .map((r) => r['body'] as String? ?? '')
            .toList();
      } catch (_) {}
    }
    return (await SharedPreferences.getInstance()).getStringList(
          _commentsKey(entryId),
        ) ??
        <String>[];
  }

  Future<void> addComment(String entryId, String body) async {
    if (_client.auth.currentUser != null) {
      await _client.from('travel_journal_comments').insert({
        'entry_id': entryId,
        'user_id': _userId,
        'body': body,
      });
      return;
    }
    final prefs = await SharedPreferences.getInstance();
    final key = _commentsKey(entryId);
    final comments = prefs.getStringList(key) ?? <String>[];
    comments.add(body);
    await prefs.setStringList(key, comments);
  }

  /// The copy on this device, without waiting for the network.
  Future<List<JournalEntry>> _loadLocal() async {
    final raw = (await SharedPreferences.getInstance()).getString(_cacheKey);
    if (raw == null) return [];
    try {
      return (jsonDecode(raw) as List)
          .whereType<Map<String, dynamic>>()
          .map(JournalEntry.fromLocal)
          .toList();
    } catch (_) {
      return [];
    }
  }

  Future<List<JournalEntry>> loadMine() async => (await _loadBoth()).merged;

  /// The merged list, and what the server has (null when it can't be reached).
  Future<({List<JournalEntry> merged, List<JournalEntry>? remote})>
  _loadBoth() async {
    final local = await _loadLocal();
    if (_client.auth.currentUser == null) return (merged: local, remote: null);
    try {
      final rows = await _client
          .from('travel_journal_entries')
          .select()
          .eq('user_id', _userId)
          .order('created_at', ascending: false);
      final remote =
          (rows as List)
              .whereType<Map<String, dynamic>>()
              .map(JournalEntry.fromJson)
              .toList();
      final byId = {for (final e in remote) e.id: e};
      for (final e in local) {
        if (e.pendingSync || !byId.containsKey(e.id) || e.tripCompleted) {
          byId[e.id] = e;
        }
      }
      final merged =
          byId.values.toList()
            ..sort((a, b) => b.createdAt.compareTo(a.createdAt));
      await _store(merged);
      return (merged: merged, remote: remote);
    } catch (_) {
      return (merged: local, remote: null);
    }
  }

  Future<List<JournalEntry>> loadCommunity() async {
    if (_client.auth.currentUser == null) {
      return (await loadMine()).where((entry) => entry.isShared).toList();
    }
    try {
      final rows = await _client
          .from('travel_journal_entries')
          .select()
          .eq('visibility', 'shared')
          .order('created_at', ascending: false)
          .limit(50);
      return (rows as List)
          .whereType<Map<String, dynamic>>()
          .map(JournalEntry.fromJson)
          .toList();
    } catch (_) {
      return const [];
    }
  }

  Future<bool> save(JournalEntry entry) async {
    var stored = entry.copyWith(pendingSync: _client.auth.currentUser != null);
    final (:merged, :remote) = await _loadBoth();
    final records = [...merged]..removeWhere((e) => e.id == entry.id);
    records.insert(0, stored);
    await _store(records);
    if (_client.auth.currentUser != null) {
      // Do not publish an entry while its selected image failed to reach the
      // private bucket. The device copy remains intact and can be retried.
      if (entry.photoBase64 != null && entry.photoPath == null) return false;
      // Without the server's copy it is unknown whether the photo was shared.
      if (remote == null) return false;
      final before = remote.where((e) => e.id == entry.id).firstOrNull;
      final oldPath = before?.photoPath;
      if (oldPath != null &&
          (oldPath != entry.photoPath ||
              (before!.isShared && !entry.isShared))) {
        await _retire(oldPath);
      }
      var moved = true;
      if (entry.photoPath != null &&
          (await _retired()).contains(entry.photoPath)) {
        final fresh = await _copyPhoto(entry.id, entry.photoPath!);
        moved = fresh != null;
        if (fresh != null) {
          stored = stored.copyWith(photoPath: fresh);
          await _store([stored, ...records.where((e) => e.id != entry.id)]);
        }
      }
      final payload =
          stored.toJson()
            ..remove('photo_base64')
            ..remove('pending_sync')
            // Kept locally until a matching Supabase column/migration exists.
            ..remove('trip_completed');
      try {
        await _client
            .from('travel_journal_entries')
            .upsert(payload, onConflict: 'id');
        // The entry is already private; only its photo still has to move.
        if (!moved) return false;
        stored = stored.copyWith(pendingSync: false);
        final synced = [...records]..removeWhere((e) => e.id == entry.id);
        synced.insert(0, stored);
        await _store(synced);
        await _removeRetiredPhotos();
        return true;
      } catch (_) {
        return false;
      }
    }
    return false;
  }

  // Someone who saw a shared photo may have kept a link to it, and a link goes
  // on working after the entry is made private. So the photo then gets a new
  // address, and the old one is deleted. Until that has worked, the old address
  // stays on this list, also when the app is closed in between.
  String get _retiredKey =>
      'tourathi.journal.old_photos.v1.${_userId.replaceAll(':', '_')}';

  Future<List<String>> _retired() async =>
      (await SharedPreferences.getInstance()).getStringList(_retiredKey) ??
      const [];

  Future<void> _retire(String path) async {
    final paths = {...await _retired(), path};
    await (await SharedPreferences.getInstance()).setStringList(
      _retiredKey,
      paths.toList(),
    );
  }

  Future<void> _removeRetiredPhotos() async {
    try {
      final all = await _retired();
      final inUse = {for (final e in await _loadLocal()) e.photoPath};
      final unused = [
        for (final path in all)
          if (!inUse.contains(path)) path,
      ];
      if (unused.isEmpty) return;
      await _client.storage.from('journal-media').remove(unused);
      final left = [
        for (final path in await _retired())
          if (!unused.contains(path)) path,
      ];
      await (await SharedPreferences.getInstance()).setStringList(
        _retiredKey,
        left,
      );
    } catch (_) {
      // Tried again at the next save or sync.
    }
  }

  /// A new address that can't be guessed, inside the author's own folder.
  String _newPath(String entryId) {
    final random = Random.secure();
    final code =
        List.generate(
          16,
          (_) => random.nextInt(256).toRadixString(16).padLeft(2, '0'),
        ).join();
    return '$_userId/$entryId-$code.jpg';
  }

  Future<String?> _copyPhoto(String entryId, String from) async {
    final to = _newPath(entryId);
    try {
      await _client.storage.from('journal-media').copy(from, to);
      return to;
    } catch (_) {
      return null;
    }
  }

  bool _syncing = false;

  /// Uploads entries that were saved while offline. Returns true if any synced.
  Future<bool> syncPending() async {
    if (_syncing || _client.auth.currentUser == null) return false;
    _syncing = true;
    var changed = false;
    try {
      final waiting = (await _loadLocal()).where((e) => e.pendingSync).toList();
      for (var entry in waiting) {
        final photo = entry.photoBytes;
        if (photo != null && entry.photoPath == null) {
          final path = await uploadPhoto(entry.id, photo);
          if (path == null) break; // Probably offline; try again later.
          entry = entry.copyWith(photoPath: path);
        }
        // Skip an entry that was edited or deleted during the upload.
        final unchanged = (await _loadLocal()).any(
          (e) =>
              e.id == entry.id && e.updatedAt.isAtSameMomentAs(entry.updatedAt),
        );
        if (!unchanged) continue;
        if (!await save(entry)) break;
        changed = true;
      }
    } catch (_) {
      // Still stored on this device; the next visit tries again.
    } finally {
      await _removeRetiredPhotos();
      _syncing = false;
    }
    return changed;
  }

  Future<String?> uploadPhoto(String entryId, List<int> bytes) async {
    if (_client.auth.currentUser == null) return null;
    final path = _newPath(entryId);
    try {
      await _client.storage
          .from('journal-media')
          .uploadBinary(
            path,
            Uint8List.fromList(bytes),
            fileOptions: const FileOptions(
              contentType: 'image/jpeg',
              upsert: true,
            ),
          );
      return path;
    } catch (_) {
      return null;
    }
  }

  Future<void> delete(JournalEntry entry) async {
    // Keep the device copy until the server confirms deletion. Otherwise an
    // offline failure silently removes the only editable copy, and the next
    // refresh can resurrect the still-public cloud entry.
    if (_client.auth.currentUser != null) {
      try {
        await _client
            .from('travel_journal_entries')
            .delete()
            .eq('id', entry.id)
            .eq('user_id', _userId);
      } catch (_) {
        throw StateError(
          'Could not delete the cloud entry. Your local copy is preserved. Retry when online.',
        );
      }
    }
    final records = [...await _loadLocal()]
      ..removeWhere((e) => e.id == entry.id);
    await _store(records);
    if (_client.auth.currentUser != null) {
      if (entry.photoPath != null) {
        await _retire(entry.photoPath!);
        await _removeRetiredPhotos();
      }
    }
  }

  Future<void> _store(List<JournalEntry> entries) async {
    final ok = await (await SharedPreferences.getInstance()).setString(
      _cacheKey,
      jsonEncode(entries.map((e) => e.toJson()).toList()),
    );
    if (!ok) throw StateError('Could not save this entry on this device.');
  }
}
