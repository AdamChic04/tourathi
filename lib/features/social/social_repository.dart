import 'dart:math';
import 'dart:typed_data';

import 'package:image_picker/image_picker.dart';
import 'package:supabase_flutter/supabase_flutter.dart';

import '../../data/mock/jordan_place_seed.dart';
import '../journal/journal_entry.dart';

/// What other people see of an account. Never an email address or phone number.
class SocialProfile {
  const SocialProfile({
    required this.id,
    required this.username,
    this.displayName = '',
    this.bio = '',
    this.avatarPath,
  });
  final String id, username, displayName, bio;
  final String? avatarPath;
  String get name => displayName.isEmpty ? username : displayName;

  /// Someone whose profile is not available, for example after a block.
  factory SocialProfile.unknown(String id) =>
      SocialProfile(id: id, username: 'traveler');

  factory SocialProfile.fromJson(Map<String, dynamic> j) => SocialProfile(
    id: j['user_id'] as String,
    username: j['username'] as String? ?? 'traveler',
    displayName: (j['display_name'] as String? ?? '').trim(),
    bio: (j['bio'] as String? ?? '').trim(),
    avatarPath: j['avatar_path'] as String?,
  );
}

class SocialPost {
  const SocialPost({
    required this.entry,
    required this.author,
    this.likes = 0,
    this.comments = 0,
    this.liked = false,
  });
  final JournalEntry entry;
  final SocialProfile author;
  final int likes, comments;
  final bool liked;

  SocialPost copyWith({int? likes, int? comments, bool? liked}) => SocialPost(
    entry: entry,
    author: author,
    likes: likes ?? this.likes,
    comments: comments ?? this.comments,
    liked: liked ?? this.liked,
  );
}

/// Older entries have a title and a text; a new post has one caption, whose
/// first words are kept as the title that the table needs.
String postCaption(JournalEntry e) {
  final title = e.title == photoOnlyTitle ? '' : e.title.trim();
  final body = e.body.trim();
  if (title.isEmpty || body.startsWith(title.replaceFirst(RegExp(r'…$'), ''))) {
    return body;
  }
  return body.isEmpty ? title : '$title\n$body';
}

const photoOnlyTitle = '📷';
String titleForCaption(String caption) {
  final line = caption.trim().split('\n').first.trim();
  if (line.isEmpty) return photoOnlyTitle;
  final letters = line.runes.toList();
  return letters.length <= 78
      ? line
      : '${String.fromCharCodes(letters.take(76)).trimRight()}…';
}

/// The place in the reader's language, whichever language it was posted in.
String? postPlace(JournalEntry e, bool ar) {
  final place =
      JordanPlaceSeed.places.where((p) => p.id == e.placeId).firstOrNull;
  return place == null ? e.placeName : (ar ? place.nameAr : place.name);
}

class SocialComment {
  const SocialComment(this.id, this.author, this.body, this.createdAt);
  final String id, body;
  final SocialProfile author;
  final DateTime createdAt;
}

class StoryItem {
  const StoryItem({
    required this.id,
    required this.userId,
    required this.body,
    required this.destination,
    required this.createdAt,
    this.photoPath,
    this.seen = false,
  });
  final String id, userId, body, destination;
  final String? photoPath;
  final DateTime createdAt;
  final bool seen;
}

/// One person's stories, oldest first, as they are watched.
class StoryGroup {
  const StoryGroup(this.author, this.items);
  final SocialProfile author;
  final List<StoryItem> items;
  bool get allSeen => items.every((s) => s.seen);
}

class InboxThread {
  const InboxThread({
    required this.id,
    required this.other,
    required this.preview,
    required this.kind,
    required this.mine,
    required this.at,
    required this.unread,
  });
  final String id, preview;

  /// text, photo or post
  final String kind;
  final SocialProfile other;
  final bool mine;
  final DateTime at;
  final int unread;
}

class DirectMessage {
  const DirectMessage({
    required this.id,
    required this.senderId,
    required this.body,
    required this.createdAt,
    this.photoPath,
    this.entryId,
    this.readAt,
  });
  final String id, senderId, body;
  final String? photoPath, entryId;
  final DateTime createdAt;
  final DateTime? readAt;

  factory DirectMessage.fromJson(Map<String, dynamic> j) => DirectMessage(
    id: j['id'] as String,
    senderId: j['sender_id'] as String,
    body: j['body'] as String? ?? '',
    photoPath: j['photo_path'] as String?,
    entryId: j['entry_id'] as String?,
    createdAt: _time(j['created_at']),
    readAt: DateTime.tryParse(j['read_at']?.toString() ?? ''),
  );
}

enum ActivityKind { like, comment, follow }

class ActivityItem {
  const ActivityItem(this.kind, this.who, this.at, {this.postId, this.text});
  final ActivityKind kind;
  final SocialProfile who;
  final DateTime at;
  final String? postId, text;
}

class PickedPhoto {
  const PickedPhoto(this.bytes, this.mime);
  final Uint8List bytes;
  final String mime;
}

DateTime _time(Object? v) =>
    DateTime.tryParse(v?.toString() ?? '')?.toLocal() ?? DateTime.now();

typedef _Row = Map<String, dynamic>;

/// Everything of the feed, stories, profiles and private chats. The database
/// decides who may see or change what; nothing here is a security check.
class SocialRepository {
  SocialRepository._();
  static final instance = SocialRepository._();

  SupabaseClient get _db => Supabase.instance.client;
  String? get myId => _db.auth.currentUser?.id;
  String get _me => myId ?? (throw StateError('Sign in required'));

  /// The new tables are not in the database yet.
  static bool notInstalled(Object e) =>
      e is PostgrestException &&
      const {
        'PGRST205',
        'PGRST202',
        'PGRST204',
        '42P01',
        '42703',
      }.contains(e.code);

  // ------------------------------------------------------------- profiles
  static const _profileColumns =
      'user_id,username,display_name,bio,avatar_path';

  Future<Map<String, SocialProfile>> profiles(Iterable<String> ids) async {
    final wanted = ids.toSet().toList();
    if (wanted.isEmpty) return const {};
    try {
      final rows = await _db
          .from('social_profiles')
          .select(_profileColumns)
          .inFilter('user_id', wanted);
      return {
        for (final r in rows) r['user_id'] as String: SocialProfile.fromJson(r),
      };
    } catch (_) {
      // Names are decoration: a post or message must still be readable.
      return const {};
    }
  }

  SocialProfile _who(Map<String, SocialProfile> all, String id) =>
      all[id] ?? SocialProfile.unknown(id);

  Future<SocialProfile?> profile(String id) async {
    final row =
        await _db
            .from('social_profiles')
            .select(_profileColumns)
            .eq('user_id', id)
            .maybeSingle();
    return row == null ? null : SocialProfile.fromJson(row);
  }

  Future<({int posts, int followers, int following, bool followed})> counts(
    String id,
  ) async {
    final me = myId;
    final answers = await Future.wait([
      _db
          .from('travel_journal_entries')
          .count()
          .eq('user_id', id)
          .eq('visibility', 'shared'),
      _db.from('social_follows').count().eq('following_id', id),
      _db.from('social_follows').count().eq('follower_id', id),
      _db
          .from('social_follows')
          .count()
          .eq('following_id', id)
          .eq('follower_id', me ?? id),
    ]);
    return (
      posts: answers[0],
      followers: answers[1],
      following: answers[2],
      followed: me != null && answers[3] > 0,
    );
  }

  Future<void> updateProfile({
    required String username,
    required String displayName,
    required String bio,
  }) =>
      _db
          .from('social_profiles')
          .update({
            'username': username,
            'display_name': displayName,
            'bio': bio,
          })
          .eq('user_id', _me)
          .select('user_id')
          .single();

  Future<String> setAvatar(PickedPhoto photo) async {
    // A new address each time, so that no phone keeps showing the old picture.
    final path = await _upload('profile-avatars', photo, 'avatar');
    final before = await profile(_me);
    await _db
        .from('social_profiles')
        .update({'avatar_path': path})
        .eq('user_id', _me)
        .select('user_id')
        .single();
    // Home reads the picture from the account itself.
    await _db.auth.updateUser(UserAttributes(data: {'avatar_path': path}));
    if (before?.avatarPath case final old?) {
      await _forgetFile('profile-avatars', old);
    }
    return path;
  }

  Future<String?> myPhone() async =>
      (await _db
              .from('account_contacts')
              .select('phone')
              .eq('user_id', _me)
              .maybeSingle())?['phone']
          as String?;

  Future<void> setPhone(String? phone) async {
    if (phone == null) {
      await _db.from('account_contacts').delete().eq('user_id', _me);
      return;
    }
    final changed = await _db
        .from('account_contacts')
        .update({
          'phone': phone,
          'updated_at': DateTime.now().toUtc().toIso8601String(),
        })
        .eq('user_id', _me)
        .select('user_id');
    if (changed.isEmpty) {
      await _db.from('account_contacts').insert({
        'user_id': _me,
        'phone': phone,
      });
    }
  }

  Future<void> follow(String id, bool follow) async {
    if (follow) {
      await _db.from('social_follows').insert({'following_id': id});
    } else {
      await _db
          .from('social_follows')
          .delete()
          .eq('follower_id', _me)
          .eq('following_id', id);
    }
  }

  Future<List<SocialProfile>> followList(
    String id, {
    required bool followers,
  }) async {
    final column = followers ? 'follower_id' : 'following_id';
    final rows = await _db
        .from('social_follows')
        .select(column)
        .eq(followers ? 'following_id' : 'follower_id', id)
        .order('created_at', ascending: false)
        .limit(200);
    final ids = [for (final r in rows) r[column] as String];
    final all = await profiles(ids);
    return [
      for (final i in ids)
        if (all[i] case final p?) p,
    ];
  }

  Future<List<SocialProfile>> searchPeople(String text) async {
    // These characters have a meaning of their own in a filter.
    final q = text.trim().replaceAll(RegExp(r'[%*,()"\\:]'), ' ').trim();
    var query = _db.from('social_profiles').select(_profileColumns);
    if (q.isNotEmpty) {
      query = query.or('username.ilike."%$q%",display_name.ilike."%$q%"');
    }
    final rows = await query.order('created_at', ascending: false).limit(40);
    final blocked = await blockedIds();
    return [
      for (final r in rows)
        if (r['user_id'] != myId && !blocked.contains(r['user_id']))
          SocialProfile.fromJson(r),
    ];
  }

  Future<Set<String>> blockedIds() async {
    if (myId == null) return const {};
    try {
      final rows = await _db.from('social_blocks').select('blocked_id');
      return {for (final r in rows) r['blocked_id'] as String};
    } catch (_) {
      return const {};
    }
  }

  Future<void> block(String id, bool block) async {
    if (block) {
      await _db.from('social_blocks').insert({'blocked_id': id});
    } else {
      await _db
          .from('social_blocks')
          .delete()
          .eq('blocker_id', _me)
          .eq('blocked_id', id);
    }
  }

  Future<void> report(String type, String id, String reason) async {
    try {
      await _db.from('content_reports').insert({
        'reporter_id': _me,
        'content_type': type,
        'content_id': id,
        'reason': reason,
        'details': '',
      });
    } on PostgrestException catch (e) {
      if (e.code != '23505') rethrow; // Already reported by this person.
    }
  }

  // ---------------------------------------------------------------- posts
  Future<List<SocialPost>> _posts(List<_Row> rows) async {
    final entries = rows.map(JournalEntry.fromJson).toList();
    final people = await profiles(entries.map((e) => e.userId));
    final stats = <String, _Row>{};
    try {
      final answer = await _db.rpc(
        'social_post_stats',
        params: {
          'ids': [for (final e in entries) e.id],
        },
      );
      for (final r in (answer as List).cast<_Row>()) {
        stats[r['entry_id'] as String] = r;
      }
    } catch (_) {
      // Without counts the posts are still worth showing.
    }
    return [
      for (final e in entries)
        SocialPost(
          entry: e,
          author: _who(people, e.userId),
          likes: (stats[e.id]?['likes'] as num?)?.toInt() ?? 0,
          comments: (stats[e.id]?['comments'] as num?)?.toInt() ?? 0,
          liked: stats[e.id]?['liked'] == true,
        ),
    ];
  }

  static const pageSize = 12;

  /// A page of the feed, from everyone or only from the people followed.
  Future<List<SocialPost>> feed({
    bool following = false,
    DateTime? before,
  }) async {
    var query = _db
        .from('travel_journal_entries')
        .select()
        .eq('visibility', 'shared');
    if (following) {
      final rows = await _db
          .from('social_follows')
          .select('following_id')
          .eq('follower_id', _me)
          .limit(500);
      if (rows.isEmpty) return const [];
      query = query.inFilter('user_id', [
        for (final r in rows) r['following_id'] as String,
        _me,
      ]);
    }
    if (before != null) {
      query = query.lt('created_at', before.toUtc().toIso8601String());
    }
    return _posts(
      await query.order('created_at', ascending: false).limit(pageSize),
    );
  }

  Future<List<SocialPost>> postsOf(String userId) async => _posts(
    await _db
        .from('travel_journal_entries')
        .select()
        .eq('user_id', userId)
        .eq('visibility', 'shared')
        .order('created_at', ascending: false)
        .limit(60),
  );

  Future<SocialPost?> post(String id) async {
    final rows = await _db.from('travel_journal_entries').select().eq('id', id);
    return rows.isEmpty ? null : (await _posts(rows)).first;
  }

  Future<void> like(String postId, bool like) async {
    if (like) {
      await _db.from('travel_journal_likes').upsert({
        'entry_id': postId,
        'user_id': _me,
      }, onConflict: 'entry_id,user_id');
    } else {
      await _db
          .from('travel_journal_likes')
          .delete()
          .eq('entry_id', postId)
          .eq('user_id', _me);
    }
  }

  Future<List<SocialComment>> comments(String postId) async {
    final rows = await _db
        .from('travel_journal_comments')
        .select()
        .eq('entry_id', postId)
        .order('created_at')
        .limit(300);
    final people = await profiles(rows.map((r) => r['user_id'] as String));
    final blocked = await blockedIds();
    return [
      for (final r in rows)
        if (!blocked.contains(r['user_id']))
          SocialComment(
            r['id'] as String,
            _who(people, r['user_id'] as String),
            r['body'] as String? ?? '',
            _time(r['created_at']),
          ),
    ];
  }

  Future<void> comment(String postId, String body) => _db
      .from('travel_journal_comments')
      .insert({'entry_id': postId, 'user_id': _me, 'body': body});

  Future<void> deleteComment(String id) =>
      _db.from('travel_journal_comments').delete().eq('id', id);

  // -------------------------------------------------------------- stories
  Future<List<StoryGroup>> stories() async {
    final rows = await _db
        .from('portal_stories')
        .select()
        .gt(
          'created_at',
          DateTime.now()
              .toUtc()
              .subtract(const Duration(hours: 24))
              .toIso8601String(),
        )
        .order('created_at')
        .limit(200);
    final seen = <String>{};
    if (rows.isNotEmpty && myId != null) {
      try {
        final views = await _db
            .from('portal_story_views')
            .select('story_id')
            .eq('viewer_id', _me)
            .inFilter('story_id', [for (final r in rows) r['id'] as String]);
        seen.addAll(views.map((v) => v['story_id'] as String));
      } catch (_) {
        // Then every ring simply shows as new.
      }
    }
    final blocked = await blockedIds();
    final byUser = <String, List<StoryItem>>{};
    for (final r in rows) {
      final user = r['user_id'] as String;
      if (blocked.contains(user)) continue;
      byUser
          .putIfAbsent(user, () => [])
          .add(
            StoryItem(
              id: r['id'] as String,
              userId: user,
              body: r['body'] as String? ?? '',
              destination: r['destination'] as String? ?? '',
              photoPath: r['photo_path'] as String?,
              createdAt: _time(r['created_at']),
              seen: user == myId || seen.contains(r['id']),
            ),
          );
    }
    final people = await profiles(byUser.keys);
    final groups = [
      for (final e in byUser.entries) StoryGroup(_who(people, e.key), e.value),
    ];
    // The person's own first, then new ones, then the most recent.
    int rank(StoryGroup g) => g.author.id == myId ? 0 : (g.allSeen ? 2 : 1);
    groups.sort((a, b) {
      final r = rank(a).compareTo(rank(b));
      return r != 0
          ? r
          : b.items.last.createdAt.compareTo(a.items.last.createdAt);
    });
    return groups;
  }

  Future<void> addStory({
    PickedPhoto? photo,
    required String body,
    required String place,
  }) async {
    final path =
        photo == null ? null : await _upload('story-media', photo, 's');
    try {
      await _db.from('portal_stories').insert({
        'body': body,
        'destination': place,
        if (path != null) 'photo_path': path,
      });
    } catch (_) {
      if (path != null) await _forgetFile('story-media', path);
      rethrow;
    }
  }

  Future<void> markSeen(StoryItem story) async {
    if (story.seen || story.userId == myId) return;
    try {
      await _db.from('portal_story_views').insert({'story_id': story.id});
    } catch (_) {
      // Seen before, or offline. Neither should interrupt watching.
    }
  }

  Future<List<SocialProfile>> viewers(String storyId) async {
    final rows = await _db
        .from('portal_story_views')
        .select('viewer_id')
        .eq('story_id', storyId)
        .order('created_at', ascending: false);
    final ids = [for (final r in rows) r['viewer_id'] as String];
    final all = await profiles(ids);
    return [for (final i in ids) _who(all, i)];
  }

  Future<void> deleteStory(StoryItem story) async {
    await _db.from('portal_stories').delete().eq('id', story.id);
    if (story.photoPath case final path?) {
      await _forgetFile('story-media', path);
    }
  }

  /// Removes this person's stories that are over, together with their photos.
  Future<void> removeOldStories() async {
    if (myId == null) return;
    try {
      final rows = await _db
          .from('portal_stories')
          .select('id,photo_path')
          .eq('user_id', _me)
          .lt(
            'created_at',
            DateTime.now()
                .toUtc()
                .subtract(const Duration(hours: 24))
                .toIso8601String(),
          );
      if (rows.isEmpty) return;
      final photos = [
        for (final r in rows)
          if (r['photo_path'] case final String path) path,
      ];
      if (photos.isNotEmpty) {
        await _db.storage.from('story-media').remove(photos);
      }
      await _db.from('portal_stories').delete().inFilter('id', [
        for (final r in rows) r['id'] as String,
      ]);
    } catch (_) {
      // Others can't see them any more; tried again next time.
    }
  }

  // ---------------------------------------------------------------- chats
  Future<List<InboxThread>> inbox() async {
    final rows = ((await _db.rpc('direct_inbox')) as List).cast<_Row>();
    final people = await profiles(rows.map((r) => r['other_id'] as String));
    final blocked = await blockedIds();
    return [
      for (final r in rows)
        if (!blocked.contains(r['other_id']))
          InboxThread(
            id: r['thread_id'] as String,
            other: _who(people, r['other_id'] as String),
            preview: r['last_body'] as String? ?? '',
            kind:
                r['last_post'] == true
                    ? 'post'
                    : r['last_photo'] == true
                    ? 'photo'
                    : 'text',
            mine: r['last_sender'] == myId,
            at: _time(r['last_at']),
            unread: (r['unread'] as num?)?.toInt() ?? 0,
          ),
    ];
  }

  Future<int> unreadMessages() async {
    if (myId == null) return 0;
    try {
      return (await inbox()).where((t) => t.unread > 0).length;
    } catch (_) {
      return 0;
    }
  }

  (String, String) _pair(String other) =>
      _me.compareTo(other) < 0 ? (_me, other) : (other, _me);

  Future<String?> threadWith(String other) async {
    final (a, b) = _pair(other);
    final row =
        await _db
            .from('direct_threads')
            .select('id')
            .eq('user_a', a)
            .eq('user_b', b)
            .maybeSingle();
    return row?['id'] as String?;
  }

  Future<String> _openThread(String other) async {
    final known = await threadWith(other);
    if (known != null) return known;
    final (a, b) = _pair(other);
    try {
      final row =
          await _db
              .from('direct_threads')
              .insert({'user_a': a, 'user_b': b})
              .select('id')
              .single();
      return row['id'] as String;
    } on PostgrestException catch (e) {
      // The other person opened the same chat a moment earlier.
      if (e.code == '23505') return (await threadWith(other))!;
      rethrow;
    }
  }

  Future<List<DirectMessage>> messages(String threadId) async {
    final rows = await _db
        .from('direct_messages')
        .select()
        .eq('thread_id', threadId)
        .order('created_at', ascending: false)
        .limit(150);
    return rows.map(DirectMessage.fromJson).toList();
  }

  Future<void> markRead(String threadId) => _db
      .from('direct_messages')
      .update({'read_at': DateTime.now().toUtc().toIso8601String()})
      .eq('thread_id', threadId)
      .neq('sender_id', _me)
      .isFilter('read_at', null);

  /// Sends and returns the chat it went to.
  Future<String> send(
    String other, {
    String body = '',
    PickedPhoto? photo,
    String? postId,
  }) async {
    final thread = await _openThread(other);
    final path = photo == null ? null : await _upload('chat-media', photo, 'c');
    try {
      await _db.from('direct_messages').insert({
        'thread_id': thread,
        'body': body,
        if (path != null) 'photo_path': path,
        if (postId != null) 'entry_id': postId,
      });
    } catch (_) {
      if (path != null) await _forgetFile('chat-media', path);
      rethrow;
    }
    return thread;
  }

  Future<void> unsend(DirectMessage message) async {
    await _db.from('direct_messages').delete().eq('id', message.id);
    if (message.photoPath case final path?) {
      await _forgetFile('chat-media', path);
    }
  }

  // ------------------------------------------------------------- activity
  Future<List<ActivityItem>> activity() async {
    final me = _me;
    final mine = await _db
        .from('travel_journal_entries')
        .select('id')
        .eq('user_id', me)
        .eq('visibility', 'shared')
        .order('created_at', ascending: false)
        .limit(100);
    final ids = [for (final r in mine) r['id'] as String];
    final answers = await Future.wait<List<_Row>>([
      if (ids.isEmpty) ...[
        Future.value(const []),
        Future.value(const []),
      ] else ...[
        _db
            .from('travel_journal_likes')
            .select()
            .inFilter('entry_id', ids)
            .neq('user_id', me)
            .order('created_at', ascending: false)
            .limit(60),
        _db
            .from('travel_journal_comments')
            .select()
            .inFilter('entry_id', ids)
            .neq('user_id', me)
            .order('created_at', ascending: false)
            .limit(60),
      ],
      _db
          .from('social_follows')
          .select()
          .eq('following_id', me)
          .order('created_at', ascending: false)
          .limit(60),
    ]);
    final people = await profiles([
      for (final r in [...answers[0], ...answers[1]]) r['user_id'] as String,
      for (final r in answers[2]) r['follower_id'] as String,
    ]);
    return [
      for (final r in answers[0])
        ActivityItem(
          ActivityKind.like,
          _who(people, r['user_id'] as String),
          _time(r['created_at']),
          postId: r['entry_id'] as String,
        ),
      for (final r in answers[1])
        ActivityItem(
          ActivityKind.comment,
          _who(people, r['user_id'] as String),
          _time(r['created_at']),
          postId: r['entry_id'] as String,
          text: r['body'] as String?,
        ),
      for (final r in answers[2])
        ActivityItem(
          ActivityKind.follow,
          _who(people, r['follower_id'] as String),
          _time(r['created_at']),
        ),
    ]..sort((a, b) => b.at.compareTo(a.at));
  }

  // --------------------------------------------------------------- photos
  static const maxPhotoBytes = 10 * 1024 * 1024;

  /// Null when the person changes their mind. Throws a [FormatException] for a
  /// file that can't be used.
  static Future<PickedPhoto?> pick(
    ImageSource source, {
    double maxSide = 1600,
  }) async {
    final file = await ImagePicker().pickImage(
      source: source,
      maxWidth: maxSide,
      maxHeight: maxSide,
      imageQuality: 82,
    );
    if (file == null) return null;
    final bytes = await file.readAsBytes();
    final mime = imageMime(bytes);
    if (mime == null || bytes.length > maxPhotoBytes) {
      throw const FormatException('Unsupported photo');
    }
    return PickedPhoto(bytes, mime);
  }

  /// From the file's own first bytes; names and labels are often wrong.
  static String? imageMime(Uint8List b) {
    bool has(int at, List<int> sign) =>
        b.length >= at + sign.length &&
        Iterable<int>.generate(sign.length).every((i) => b[at + i] == sign[i]);
    if (has(0, const [0xFF, 0xD8, 0xFF])) return 'image/jpeg';
    if (has(0, const [0x89, 0x50, 0x4E, 0x47])) return 'image/png';
    if (has(0, 'RIFF'.codeUnits) && has(8, 'WEBP'.codeUnits)) {
      return 'image/webp';
    }
    return null;
  }

  Future<String> _upload(
    String bucket,
    PickedPhoto photo,
    String prefix,
  ) async {
    final random = Random.secure();
    final code =
        List.generate(
          16,
          (_) => random.nextInt(256).toRadixString(16).padLeft(2, '0'),
        ).join();
    final path = '$_me/$prefix-$code.${photo.mime.split('/').last}';
    await _db.storage
        .from(bucket)
        .uploadBinary(
          path,
          photo.bytes,
          fileOptions: FileOptions(contentType: photo.mime),
        );
    return path;
  }

  Future<void> _forgetFile(String bucket, String path) async {
    try {
      await _db.storage.from(bucket).remove([path]);
    } catch (_) {
      // Nothing points to it any more.
    }
  }

  final _links = <String, ({Future<String> url, DateTime until})>{};

  /// A temporary link to a private photo, asked for once and then reused.
  Future<String> photoUrl(String bucket, String path) {
    final key = '$myId|$bucket/$path';
    final known = _links[key];
    if (known != null && known.until.isAfter(DateTime.now())) return known.url;
    final url = _db.storage.from(bucket).createSignedUrl(path, 3600);
    _links[key] = (
      url: url,
      until: DateTime.now().add(const Duration(minutes: 50)),
    );
    url.then<void>(
      (_) {},
      onError: (Object _) {
        _links.remove(key);
      },
    );
    return url;
  }

  // -------------------------------------------------------------- account
  static const _buckets = [
    'profile-avatars',
    'journal-media',
    'story-media',
    'chat-media',
    'food-meal-photos',
    'market-photos',
  ];

  /// Deletes the account and everything that belongs to it. Photos go first:
  /// afterwards nobody would be allowed to remove them.
  Future<void> deleteAccount() async {
    final me = _me;
    await _db.rpc('prepare_account_deletion');
    for (final bucket in _buckets) {
      final storage = _db.storage.from(bucket);
      for (var round = 0; round < 50; round++) {
        final List<FileObject> files;
        try {
          files = await storage.list(path: me);
        } on StorageException {
          break; // This kind of photo is not set up in the database.
        }
        if (files.isEmpty) break;
        final gone = await storage.remove([
          for (final f in files) '$me/${f.name}',
        ]);
        if (gone.isEmpty) break;
      }
    }
    await _db.rpc('delete_my_account');
    try {
      await _db.auth.signOut(scope: SignOutScope.local);
    } catch (_) {
      // The account no longer exists; the session ends by itself.
    }
  }
}
