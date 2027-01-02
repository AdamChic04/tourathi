import 'package:flutter/material.dart';

import 'heritage_design.dart';
import '../../features/notices/notices.dart';
import '../theme/app_typography.dart';

/// Responsive shell shared by workspace sections.
class WorkspaceFrame extends StatelessWidget {
  const WorkspaceFrame({
    super.key,
    required this.title,
    required this.administration,
    required this.refreshLabel,
    required this.loading,
    required this.onRefresh,
    required this.sidebar,
    required this.content,
    required this.section,
    this.floatingActionButton,
  });

  final String title, administration, refreshLabel;
  final bool loading;
  final VoidCallback onRefresh;
  final Widget Function(VoidCallback? close) sidebar;
  final Widget content;
  final int section;
  final Widget? floatingActionButton;

  @override
  Widget build(BuildContext context) => LayoutBuilder(
    builder: (context, constraints) {
      final wide = constraints.maxWidth >= 820;
      return Scaffold(
        backgroundColor: Heritage.deep,
        floatingActionButton: floatingActionButton,
        drawer:
            wide
                ? null
                : Drawer(
                  width: 270,
                  backgroundColor: Heritage.forest,
                  child: sidebar(() => Navigator.of(context).pop()),
                ),
        appBar: AppBar(
          backgroundColor: Heritage.forest,
          foregroundColor: Heritage.cream,
          automaticallyImplyLeading: !wide,
          elevation: 0,
          title: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                administration,
                style: Heritage.label.copyWith(fontSize: 12),
              ),
              Text(
                title,
                style: const TextStyle(
                  color: Heritage.cream,
                  fontFamily: AppTypography.displayFont,
                  fontFamilyFallback: AppTypography.displayFallback,
                  fontSize: 20,
                  fontWeight: FontWeight.w700,
                ),
              ),
            ],
          ),
          actions: [
            const NoticeBell(color: Heritage.gold),
            IconButton(
              tooltip: refreshLabel,
              onPressed: loading ? null : onRefresh,
              icon: const Icon(Icons.refresh, color: Heritage.gold),
            ),
            const SizedBox(width: 12),
          ],
        ),
        body: SafeArea(
          child: HeritageBackdrop(
            child: Row(
              children: [
                if (wide) ...[
                  sidebar(null),
                  VerticalDivider(
                    width: 1,
                    color: Heritage.gold.withValues(alpha: .2),
                  ),
                ],
                Expanded(
                  child: AnimatedSwitcher(
                    duration: const Duration(milliseconds: 180),
                    child: KeyedSubtree(key: ValueKey(section), child: content),
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    },
  );
}
