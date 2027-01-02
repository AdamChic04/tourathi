import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../core/providers/app_provider.dart';
import '../../core/words.dart';
import '../social/social_widgets.dart';
import 'market_repository.dart';
import 'marketplace_screen.dart';
import 'product_widgets.dart';
import 'reviews.dart';

/// Everything one seller offers, with the ratings of buyers.
class ShopScreen extends StatefulWidget {
  const ShopScreen({super.key, required this.userId, required this.name});
  final String userId, name;
  @override
  State<ShopScreen> createState() => _ShopScreenState();
}

class _ShopScreenState extends State<ShopScreen> {
  List<MarketRow>? _goods;
  Object? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() => _error = null);
    try {
      final goods = await MarketRepository.instance.onSale(
        seller: widget.userId,
      );
      if (mounted) setState(() => _goods = goods);
    } catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  @override
  Widget build(BuildContext context) {
    context.watch<AppProvider>();
    return Scaffold(
      appBar: AppBar(title: Text(widget.name)),
      body: Center(
        child: ConstrainedBox(
          constraints: const BoxConstraints(maxWidth: 760),
          child: ListView(
            padding: const EdgeInsets.fromLTRB(16, 10, 16, 30),
            children: [
              SellerBox(
                userId: widget.userId,
                name: widget.name,
                about: widget.name,
                ownPage: true,
              ),
              const SizedBox(height: 16),
              if (_error != null)
                SocialRetry(error: _error!, onRetry: _load)
              else if (_goods == null)
                const LinearProgressIndicator()
              else if (_goods!.isEmpty)
                Text(
                  context.say(
                    'No products are on sale yet.',
                    'لا توجد منتجات معروضة للبيع بعد.',
                  ),
                ),
              for (final p in _goods ?? const <MarketRow>[])
                ProductCard(
                  key: ValueKey(p['id']),
                  product: p,
                  onTap:
                      () => Navigator.of(context).push<bool>(
                        MaterialPageRoute(
                          builder: (_) => ProductScreen(product: p),
                        ),
                      ),
                ),
              ReviewList(seller: widget.userId),
            ],
          ),
        ),
      ),
    );
  }
}
