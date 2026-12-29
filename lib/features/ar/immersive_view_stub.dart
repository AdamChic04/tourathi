import 'package:flutter/widgets.dart';
class ImmersiveView extends StatelessWidget {
  const ImmersiveView({super.key, required this.site, required this.arabic});
  final String site;
  final bool arabic;
  @override
  Widget build(BuildContext context) => Center(child: Text(arabic ? 'هذه التجربة غير متاحة على الجهاز.' : 'This experience is unavailable on this device.', style: const TextStyle(color: Color(0xffffffff))));
}
