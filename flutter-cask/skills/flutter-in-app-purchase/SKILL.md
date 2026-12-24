---
name: flutter-in-app-purchase
user-invocable: true
description: In-app purchases (subscriptions, consumables, non-consumables)
metadata:
  version: "1.1.0"
  category: flutter-lib
  type: unit
  style: guide
  triggers: [in_app_purchase, IAP, in-app purchase, subscription, purchase]
---

# Flutter In-App Purchase

In-app purchases on the App Store and Play Store. Supports subscriptions, consumables, and non-consumables.

---

## Installation

```bash
flutter pub add in_app_purchase
```

## Prerequisites

- App Store Connect: register in-app products and complete agreements
- Google Play Console: register in-app products and configure the license key

---

## Quick Reference

### Initialization

```dart
import 'package:in_app_purchase/in_app_purchase.dart';

class IAPService {
  final _iap = InAppPurchase.instance;
  late StreamSubscription<List<PurchaseDetails>> _subscription;

  Future<void> init() async {
    // listen first: purchases the last session did not finish can arrive at once
    _subscription = _iap.purchaseStream.listen(
      _handlePurchaseUpdates,
      onError: (error) => print('Purchase error: $error'),
    );

    final available = await _iap.isAvailable();
    if (!available) return;

    // Android sends unfinished purchases only when asked;
    // this also returns everything the user already owns, as restored
    await _iap.restorePurchases();
  }

  void dispose() {
    _subscription.cancel();
  }
}
```

### Load Products

```dart
Future<List<ProductDetails>> loadProducts() async {
  const productIds = {'premium_monthly', 'premium_yearly', 'coins_100'};
  final response = await _iap.queryProductDetails(productIds);

  if (response.notFoundIDs.isNotEmpty) {
    print('Products not found: ${response.notFoundIDs}');
  }

  return response.productDetails;
}
```

### Initiate a Purchase

```dart
Future<void> buyProduct(ProductDetails product) async {
  final purchaseParam = PurchaseParam(productDetails: product);

  if (product.id.startsWith('premium_')) {
    // subscription product (premium_monthly, premium_yearly)
    await _iap.buyNonConsumable(purchaseParam: purchaseParam);
  } else {
    // consumable product
    await _iap.buyConsumable(purchaseParam: purchaseParam);
  }
}
```

### Handle Purchase Updates

```dart
Future<void> _handlePurchaseUpdates(List<PurchaseDetails> purchases) async {
  for (final purchase in purchases) {
    switch (purchase.status) {
      case PurchaseStatus.pending:
        // show payment-in-progress UI
        break;

      case PurchaseStatus.purchased:
      case PurchaseStatus.restored:
        // verify on the server and enable features before the purchase is completed below
        await _verifyAndDeliver(purchase);
        break;

      case PurchaseStatus.error:
        _handleError(purchase.error!);
        break;

      case PurchaseStatus.canceled:
        // user cancelled
        break;
    }

    // complete the purchase (required!)
    if (purchase.pendingCompletePurchase) {
      await _iap.completePurchase(purchase);
    }
  }
}
```

### Server Verification

```dart
Future<void> _verifyAndDeliver(PurchaseDetails purchase) async {
  // verify the receipt on your server
  final verified = await verifyOnServer(
    productId: purchase.productID,
    receipt: purchase.verificationData.serverVerificationData,
    source: purchase.verificationData.source,  // 'app_store' or 'google_play'
  );

  if (verified) {
    // enable premium features
    await enablePremium(purchase.productID);
  }
}
```

### Restore Purchases

```dart
Future<void> restorePurchases() async {
  await _iap.restorePurchases();
  // purchases are delivered via purchaseStream with a restored status
}
```

### UI Example

```dart
class SubscriptionPage extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return FutureBuilder<List<ProductDetails>>(
      future: iapService.loadProducts(),
      builder: (context, snapshot) {
        if (!snapshot.hasData) return CircularProgressIndicator();

        return ListView(
          children: snapshot.data!.map((product) => ListTile(
            title: Text(product.title),
            subtitle: Text(product.description),
            trailing: ElevatedButton(
              onPressed: () => iapService.buyProduct(product),
              child: Text(product.price),
            ),
          )).toList(),
        );
      },
    );
  }
}
```

---

## Common Issues

| Issue | Fix |
|------|------|
| The same subscription appears several times (Android) | Google Play returns one entry per base plan and offer; choose by `basePlanId` |
| Products not showing | Check store product registration status and review completion |
| Cannot test | Use sandbox or test accounts |
| Receipt verification | Always verify on the server; do not trust the client |
| Skipping completePurchase | Must be called, otherwise the purchase may be refunded |
| Subscription renewal | Sync status via server-side webhooks |

---

## Changelog

### [1.1.0] - 2026-03-01
- Initial release
