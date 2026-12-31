# A template for each type of test

Choose the type and the folder with
[architecture.md](../../flutter-test-conventions/references/architecture.md). The shared
tools (`FakeServer`, `pumpScreen`, robots...) are in [test-harness.md](test-harness.md).
The examples are from a cart app named `shop`. Replace `CartRepository` and `CartScreen`
with classes of the project and keep the shape.

A database, accessibility, time zones, a lost connection, links, permissions, secrets,
performance or a comparison with the real API: [special-tests.md](special-tests.md).

Every test has the same shape, with a blank line between the parts:

```text
arrange   the data that decides the result is right here
act       exactly one thing
assert    values written literally, taken from the requirement
```

## 1. Plain logic

Check both sides of every limit. `withClock` sets the time:

```dart
// test/domain/offer_test.dart
import 'package:clock/clock.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/domain/offer.dart';

void main() {
  group('Offer', () {
    final offer = Offer(endsAt: DateTime.utc(2026, 3, 1, 12));

    test('is active one second before it ends', () {
      withClock(Clock.fixed(DateTime.utc(2026, 3, 1, 11, 59, 59)), () {
        expect(offer.isActive, isTrue);
      });
    });

    test('is over at the moment it ends', () {
      withClock(Clock.fixed(DateTime.utc(2026, 3, 1, 12)), () {
        expect(offer.isActive, isFalse);
      });
    });
  });
}
```

For timers use `fakeAsync`, and also check the moment **before** the limit:

```dart
test('typing searches once, 300 ms after the last key', () {
  fakeAsync((async) {
    final searches = <String>[];
    final box = SearchBox(searches.add)..type('t');
    async.elapse(const Duration(milliseconds: 200));
    box.type('te');

    async.elapse(const Duration(milliseconds: 299));
    expect(searches, isEmpty);

    async.elapse(const Duration(milliseconds: 1));
    expect(searches, ['te']);
  });
});
```

- `fakeAsync` and `tester.pump` move `clock.now()`, but **not** `DateTime.now()`.

## 2. A class that calls the API

Keep the class and its JSON parsing real, fake only the server:

```dart
// test/data/cart_repository_test.dart
import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:shop/data/cart_repository.dart';

import '../../testing/fake_server.dart';

void main() {
  group('HttpCartRepository', () {
    late FakeServer server;
    late HttpCartRepository repository;

    setUp(() {
      server = FakeServer();
      repository = HttpCartRepository(server.client);
    });

    tearDown(() => server.expectNoUnexpectedRequests());

    test('load reads id, name and price of each item', () async {
      server.on(
        'GET',
        '/cart',
        (_) => jsonResponse(
          '{"items": [{"id": "a", "name": "Matcha 抹茶", "price": 12500}]}',
        ),
      );

      final items = await repository.load();

      expect(items, hasLength(1));
      expect(items.single.id, 'a');
      expect(items.single.name, 'Matcha 抹茶');
      expect(items.single.price, 12500);
    });

    test('load throws CartException when the server fails', () async {
      server.on('GET', '/cart', (_) => jsonResponse('', status: 500));

      await expectLater(repository.load(), throwsA(isA<CartException>()));
    });

    test('remove sends the id of the item', () async {
      server.on('POST', '/cart/remove', (_) => jsonResponse(''));

      await repository.remove('a');

      final request = server.sent('POST', '/cart/remove').single;
      expect(jsonDecode(request.body), {'id': 'a'});
    });
  });
}
```

- The JSON is written in the test because the field names are what is being checked. With
  `cartJson` here, the same wrong field name in both places would go unnoticed.
- There is always a test for a server error.
- Keep the `tearDown` line. An unknown route gets a 501, which is an error too, so without
  this line the "server fails" test stays green when the app calls the wrong path.

## 3. A state class

```dart
// test/ui/cart/cart_view_model_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/ui/cart/cart_view_model.dart';

import '../../../testing/fakes/fake_cart_repository.dart';
import '../../../testing/fixtures/cart.dart';

void main() {
  group('CartViewModel', () {
    test('total adds up the prices of all items', () async {
      final model = CartViewModel(
        FakeCartRepository([
          cartItem(id: 'a', price: 10),
          cartItem(id: 'b', price: 25),
        ]),
      );

      await model.load();

      expect(model.total, 35);
    });

    test('an item comes back when the server refuses to remove it', () async {
      final repository = FakeCartRepository([cartItem(id: 'a')]);
      final model = CartViewModel(repository);
      await model.load();
      repository.failing = true;

      await model.remove('a');

      expect(model.items.map((item) => item.id), ['a']);
      expect(model.removeFailed, isTrue);
    });
  });
}
```

With Bloc or Cubit, check the sequence of states with `blocTest`:

```dart
blocTest<CartCubit, CartState>(
  'load emits loading, then the items',
  build: () => CartCubit(FakeCartRepository([cartItem(name: 'Tea')])),
  act: (cubit) => cubit.load(),
  expect: () => [
    isA<CartLoading>(),
    isA<CartReady>().having((state) => state.names, 'names', ['Tea']),
  ],
);
```

- Check the state, not that `repository.load()` was called (AT-05).

## 4. A widget test

```dart
// test/ui/cart/cart_screen_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/ui/cart/cart_screen.dart';

import '../../../testing/app.dart';
import '../../../testing/fakes/fake_cart_repository.dart';
import '../../../testing/fixtures/cart.dart';

void main() {
  group('CartScreen', () {
    testWidgets('an empty cart says so', (tester) async {
      await tester.pumpScreen(CartScreen(repository: FakeCartRepository()));
      await tester.pump();

      expect(find.text('Your cart is empty'), findsOneWidget);
    });

    testWidgets('Retry loads the cart after a failure', (tester) async {
      final repository = FakeCartRepository([cartItem(name: 'Tea')])
        ..failing = true;
      await tester.pumpScreen(CartScreen(repository: repository));
      await tester.pump();
      repository.failing = false;

      await tester.tap(find.text('Retry'));
      await tester.pump();

      expect(find.text('Tea'), findsOneWidget);
    });
  });
}
```

- The first `pump()` lets the fake data reach the screen. With an animation, use
  `pump(const Duration(milliseconds: 300))`.
- Find elements in the order given by AT-23. When the screen has a robot, use its finders;
  otherwise a plain `find` in the test is fine.
- `pumpScreen` has one screen only, so it cannot check "goes back" or "stays on this
  screen". Check those in a flow test.

Hold the server's answer with a `Completer` to check what happens meanwhile; do not use
`Future.delayed` (AT-15). Example, tapping twice:

```dart
testWidgets('tapping Save twice while the server is busy sends once', (
  tester,
) async {
  final answer = Completer<http.Response>();
  final server = FakeServer()..on('POST', '/items', (_) => answer.future);
  await tester.pumpScreen(SaveForm(server.client));
  await tester.enterText(nameField, 'Tea');
  await tester.pump();

  await tester.tapWhenReady(save);
  await tester.tapWhenReady(save);
  answer.complete(jsonResponse('{}'));
  await tester.closeApp();

  expect(server.sent('POST', '/items'), hasLength(1));
});
```

- `tapWhenReady` redraws between the taps, as with a real person: two quick taps are
  further apart than one frame.
- When the button disappears after the first tap, do the second with `tester.tapAt` at the
  old position.

## 5. A golden test

For a small widget used in many places: a button, a badge, a card. An image of a whole
screen changes with every small edit, and people stop looking at it. One image per state:

```dart
// test/ui/widgets/price_tag_golden_test.dart
@Tags(['golden'])
library;

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/ui/widgets/price_tag.dart';

import '../../../testing/app.dart';

void main() {
  testWidgets('price tag of an item on sale', (tester) async {
    tester.view
      ..physicalSize = const Size(200, 100)
      ..devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpScreen(
      const Center(child: PriceTag(price: 12500, onSale: true)),
    );

    await expectLater(
      find.byType(PriceTag),
      matchesGoldenFile('goldens/price_tag_on_sale.png'),
    );
  });
}
```

Create the image with `flutter test --update-goldens --tags golden`, then **open it and
look** before committing. By default text is drawn as boxes; that is normal.

- Make and compare the images on the same operating system and Flutter version, because
  text is [drawn differently](https://api.flutter.dev/flutter/flutter_test/matchesGoldenFile.html). When developers and CI differ, agree on one of them first.
- Fix everything that changes the image: size, theme, language, data, time, animation.
- A red golden is a question, not a reason to run `--update-goldens`. A changed image is
  reviewed like code: open the old one and the new one.

## 6. A flow test

```dart
// test/flows/remove_from_cart_flow_test.dart
@Tags(['flow'])
library;

import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';

import '../../testing/app.dart';
import '../../testing/fake_server.dart';
import '../../testing/fixtures/cart.dart';
import '../../testing/robots/cart_robot.dart';

void main() {
  testWidgets('removing an item sends it once and takes it off the screen', (
    tester,
  ) async {
    final server = await tester.startApp(
      routes: (server) => server
        ..on(
          'GET',
          '/cart',
          (_) => jsonResponse(cartJson([cartItem(id: 'a', name: 'Tea')])),
        )
        ..on('POST', '/cart/remove', (_) => jsonResponse('')),
    );
    final cart = CartRobot(tester);
    await cart.open();

    await cart.remove('Tea');
    await tester.waitFor(find.text('Your cart is empty'));

    await tester.closeApp();
    final request = server.sent('POST', '/cart/remove').single;
    expect(jsonDecode(request.body), {'id': 'a'});
  });

  testWidgets('an item returns with a message when removing it fails', (
    tester,
  ) async {
    final server = await tester.startApp(
      routes: (server) => server
        ..on(
          'GET',
          '/cart',
          (_) => jsonResponse(cartJson([cartItem(id: 'a', name: 'Tea')])),
        )
        ..on('POST', '/cart/remove', (_) => jsonResponse('', status: 500)),
    );
    final cart = CartRobot(tester);
    await cart.open();

    await cart.remove('Tea');

    await tester.waitFor(CartRobot.removeFailed);
    expect(CartRobot.item('a'), findsOneWidget);

    await tester.closeApp();
    expect(server.sent('POST', '/cart/remove'), hasLength(1));
  });
}
```

- Check the screen before `closeApp` and count requests after it. Only then does a second
  request, sent a second later, get caught (AT-06, AT-07).
- The body reads like a story: open the cart, remove an item, see an empty cart. There is
  no `find.byKey`.

## 7. A test on a device

Use the same robots and the same fake server:

```dart
// integration_test/remove_from_cart_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';

import '../testing/app.dart';
import '../testing/fake_server.dart';
import '../testing/fixtures/cart.dart';
import '../testing/robots/cart_robot.dart';

void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('a person removes the only item from the cart', (tester) async {
    final server = await tester.startApp(
      routes: (server) => server
        ..on(
          'GET',
          '/cart',
          (_) => jsonResponse(cartJson([cartItem(id: 'a', name: 'Tea')])),
        )
        ..on('POST', '/cart/remove', (_) => jsonResponse('')),
    );
    final cart = CartRobot(tester);
    await cart.open();

    await cart.remove('Tea');

    await tester.waitFor(find.text('Your cart is empty'));
    await tester.closeApp();
    expect(server.sent('POST', '/cart/remove'), hasLength(1));
  });
}
```

Write one only when a flow test cannot prove the behavior (AT-30), plus a few for the most
important journeys. To touch the system UI, use Patrol. It needs the package, its command-line tool
and a change in the Android and iOS projects; follow [its setup](https://patrol.leancode.co/documentation) first:

```dart
// patrol_test/remove_from_cart_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:patrol/patrol.dart';

import '../testing/app.dart';
import '../testing/fake_server.dart';
import '../testing/fixtures/cart.dart';
import '../testing/robots/cart_robot.dart';

void main() {
  patrolTest('a person allows notifications and opens the cart', ($) async {
    await $.tester.startApp(
      routes: (server) => server.on(
        'GET',
        '/cart',
        (_) => jsonResponse(cartJson([cartItem(name: 'Tea')])),
      ),
    );
    // A fresh install always asks. The test fails when the dialog is missing.
    await $.platform.mobile.grantPermissionWhenInUse();

    await CartRobot($.tester).open();

    await $.tester.waitFor(find.text('Tea'));
  });
}
```

## 8. Lines you often need

| Need | Write |
|---|---|
| Type text | `await tester.enterText(field, 'Tea');` then `await tester.pump();` |
| A button is disabled | `expect(tester.widget<FilledButton>(save).onPressed, isNull);` |
| A is above B | `expect(tester.getTopLeft(a).dy, lessThan(tester.getTopLeft(b).dy));` |
| Scroll to a row | `await tester.scrollUntilVisible(find.text('row 80'), 300);` |
| Still on the same screen | `await tester.pump(const Duration(seconds: 1));` and only then check. Right away, a closing screen is still in the tree |
| "23 hours ago" in a widget test | Count from `clock.now()`, for example `clock.now().subtract(const Duration(hours: 23))` |
| A wait helper must fail | `expectLater(() => tester.waitFor(...), throwsA(isA<TestFailure>()))`, with the `() =>` |
| Skip a widget test with a reason | Wrap it in `group('...', skip: 'TICKET-1: ...', () {...})`. The `skip` of `testWidgets` only takes true or false |

## Before calling it done

1. Break the app exactly where the test points; the test must go red.
2. Run it several times in random order (three is our own default); every run must be green.
3. `flutter analyze` reports nothing in the new files.
