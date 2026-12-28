import 'package:flutter/material.dart';

import '../../core/words.dart';
import '../../data/mock/jordan_place_seed.dart';
import '../../data/models/models.dart';

/// "Add a place": any of the app's places, found by typing.
class PlaceField extends StatelessWidget {
  const PlaceField({super.key, required this.place, required this.onChanged});
  final Place? place;
  final ValueChanged<Place?> onChanged;

  Future<void> _choose(BuildContext context) async {
    final chosen = await showModalBottomSheet<Place>(
      context: context,
      isScrollControlled: true,
      useSafeArea: true,
      showDragHandle: true,
      builder: (_) => const _PlaceSheet(),
    );
    if (chosen != null) onChanged(chosen);
  }

  @override
  Widget build(BuildContext context) => ListTile(
    contentPadding: const EdgeInsets.symmetric(horizontal: 4),
    leading: const Icon(Icons.place_outlined),
    title: Text(
      place == null
          ? context.say('Add a place', 'أضف مكانًا')
          : context.say(place!.name, place!.nameAr),
    ),
    trailing:
        place == null
            ? const Icon(Icons.chevron_right_rounded)
            : IconButton(
              tooltip: context.say('Remove', 'إزالة'),
              onPressed: () => onChanged(null),
              icon: const Icon(Icons.close_rounded),
            ),
    onTap: () => _choose(context),
  );
}

class _PlaceSheet extends StatefulWidget {
  const _PlaceSheet();
  @override
  State<_PlaceSheet> createState() => _PlaceSheetState();
}

class _PlaceSheetState extends State<_PlaceSheet> {
  String _query = '';
  @override
  Widget build(BuildContext context) {
    final q = _query.trim().toLowerCase();
    final places =
        JordanPlaceSeed.places
            .where(
              (p) =>
                  p.name.toLowerCase().contains(q) ||
                  p.nameAr.contains(q) ||
                  p.location.toLowerCase().contains(q),
            )
            .toList();
    return Padding(
      padding: EdgeInsets.only(bottom: MediaQuery.viewInsetsOf(context).bottom),
      child: SizedBox(
        height: MediaQuery.sizeOf(context).height * .7,
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 8),
              child: TextField(
                autofocus: true,
                onChanged: (v) => setState(() => _query = v),
                decoration: InputDecoration(
                  prefixIcon: const Icon(Icons.search_rounded),
                  hintText: context.say('Search places', 'ابحث عن مكان'),
                ),
              ),
            ),
            Expanded(
              child: ListView.builder(
                itemCount: places.length,
                itemBuilder: (context, i) {
                  final p = places[i];
                  return ListTile(
                    title: Text(context.say(p.name, p.nameAr)),
                    subtitle: Text(context.say(p.location, p.locationAr)),
                    onTap: () => Navigator.pop(context, p),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }
}
