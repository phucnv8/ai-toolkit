# Templates for special kinds of test

The everyday types are in [test-templates.md](test-templates.md). This file covers what a
mobile app needs besides them. The examples use the same cart app named `shop` and the
tools of [test-harness.md](test-harness.md).

| The change touches | Write | Section |
|---|---|---|
| Reading or writing the database on the phone | A test on an in-memory database | 1 |
| Its tables or columns | An upgrade test from every released version | 2 |
| A fixture of an API another team owns | A comparison with the real server | 3 |
| A shared widget or a new screen | Labels, tap size, large text | 4 |
| Days, deadlines, opening hours | A case near midnight, in two time zones | 5 |
| Data that must be fresh after a break | Background and return | 6 |
| Sending something | The connection lost at three moments | 7 |
| Links from outside | Own links and hostile ones | 8 |
| A system permission | All three answers | 9 |
| Login, tokens, logging | Secrets stay hidden | 10 |
| A long list, images, startup | A measurement on a phone | 11 |

When a project has decided not to do one of these yet, its project skill says so. Then do
not add it and do not report it as missing.

Some widget samples below use one `pump()` after an action. That is enough because the fake
answers at once and the next `expect` looks for something that must appear. In any other case
wait for the condition (AT-16).

## 1. The database on the phone

Open it in memory for each test and close it afterwards. Seed only what the test is about,
in its body (AT-12, AT-18). The example uses `drift`; other packages work the same way.

```dart
// test/data/cart_cache_test.dart
import 'package:drift/native.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/data/cart_cache.dart';
import 'package:shop/data/shop_database.dart';
import 'package:shop/domain/cart_item.dart';

import '../../testing/fixtures/cart.dart';

/// An in-memory cache that already holds [items].
Future<CartCache> _cacheWith(List<CartItem> items) async {
  final db = ShopDatabase(NativeDatabase.memory());
  addTearDown(db.close);
  final cache = CartCache(db);
  await cache.save(items);
  return cache;
}

void main() {
  test('load returns the items saved before', () async {
    final cache = await _cacheWith([cartItem(id: 'a'), cartItem(id: 'b')]);

    final items = await cache.load();

    expect(items.map((item) => item.id), unorderedEquals(['a', 'b']));
  });

  test('saving an item again replaces it', () async {
    final cache = await _cacheWith([cartItem(id: 'a', price: 10)]);

    await cache.save([cartItem(id: 'a', price: 12)]);

    expect((await cache.load()).single.price, 12);
  });
}
```

- Do not seed in `setUpAll`: a test that deletes a row then breaks the next one.
- On Linux, install SQLite first: `libsqlite3-dev` on Debian and Ubuntu.
- Data on a **backend** is seeded through its API, not by writing to its tables. Direct
  writes skip its checks and create data that cannot exist.

## 2. An upgrade of that database

People who update the app still have the old file. The old structure must come from a saved
file: an "old" database built from today's code already has the new column, so a forgotten
migration stays green.

The example needs `drift_dev` as a dev dependency. With another package, keep a database file
made by each released version among the fixtures, open a **copy** of it with today's code, and
make the same checks.

```bash
# Before changing a table, and again after raising schemaVersion:
dart run drift_dev schema dump lib/data/shop_database.dart drift_schemas/
# Then generate the helper the test uses:
dart run drift_dev schema generate drift_schemas/ test/generated_migrations/
```

`schema dump` saves the version that is in the code now. For an older version, run it on
the commit that still had it.

```dart
// test/data/shop_database_upgrade_test.dart
import 'package:drift_dev/api/migrations_native.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/data/cart_cache.dart';
import 'package:shop/data/shop_database.dart';

import '../generated_migrations/schema.dart';

void main() {
  test('an update from version 1 keeps the saved items', () async {
    final verifier = SchemaVerifier(GeneratedHelper());
    final old = await verifier.schemaAt(1);
    old.rawDatabase.execute(
      "INSERT INTO saved_items (id, name, price) VALUES ('a', 'Tea', 10)",
    );
    final db = ShopDatabase(old.newConnection());
    addTearDown(db.close);

    await verifier.migrateAndValidate(
      db,
      2,
      options: const ValidationOptions(validateDropped: true),
    );

    expect((await CartCache(db).load()).single.name, 'Tea');
  });
}
```

- Two checks: the structure equals that of a fresh install, and the data is still there.
- `validateDropped` is off by default. Without it, a table that should be gone goes
  unnoticed.
- Test every released version up to the newest one, not only the last step.

## 3. Fixtures against the real server

A fixture is written by hand. When the backend renames a field, every test stays green and
the app breaks. This test calls the real server and compares the **shape**, never the
values. Run it on a schedule, outside the tests that block a merge; when it goes red,
someone gets the task to fix the fixture or talk to the backend team.

```dart
// testing/shape_diff.dart
/// Where [real] no longer has the shape of [sample]. Empty means it matches.
List<String> shapeDiff(Object? sample, Object? real, [String path = r'$']) {
  // null says nothing about the type.
  if (sample == null || real == null) return const [];
  if (sample is Map<String, dynamic>) {
    if (real is! Map<String, dynamic>) return ['$path: no longer an object'];
    return [
      for (final MapEntry(:key, :value) in sample.entries)
        if (real.containsKey(key))
          ...shapeDiff(value, real[key], '$path.$key')
        else
          '$path.$key: no longer sent',
    ];
  }
  if (sample is List) {
    if (real is! List) return ['$path: no longer a list'];
    if (sample.isEmpty || real.isEmpty) return const [];
    return shapeDiff(sample.first, real.first, '$path[0]');
  }
  final same = switch (sample) {
    num() => real is num,
    String() => real is String,
    _ => real is bool,
  };
  return same
      ? const []
      : ['$path: was ${sample.runtimeType}, now ${real.runtimeType}'];
}
```

```dart
// test/testing/shape_diff_test.dart
import 'package:flutter_test/flutter_test.dart';

import '../../testing/shape_diff.dart';

void main() {
  const sample = {
    'id': 'a',
    'shop': {'name': 'Tea house'},
  };

  test('other values and new fields are fine', () {
    final real = {
      'id': 'b',
      'shop': {'name': 'Cake house', 'city': 'Hue'},
    };

    expect(shapeDiff(sample, real), isEmpty);
  });

  test('a missing field and a changed type are reported', () {
    final real = {'id': 7, 'shop': <String, dynamic>{}};

    expect(shapeDiff(sample, real), [
      r'$.id: was String, now int',
      r'$.shop.name: no longer sent',
    ]);
  });
}
```

```dart
// test/live/cart_contract_test.dart
@Tags(['live'])
library;

import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:shop/domain/cart_item.dart';

import '../../testing/fixtures/cart.dart';
import '../../testing/shape_diff.dart';

void main() {
  // test(), not testWidgets(): in a widget test Flutter answers 400 to every call.
  test('GET /cart still has the shape of our fixture', () async {
    final env = Platform.environment;
    final response = await http.get(
      Uri.parse('${env['API_BASE']}/cart'),
      headers: {'authorization': 'Bearer ${env['API_TOKEN']}'},
    );
    expect(response.statusCode, 200);
    final real = jsonDecode(response.body) as Map<String, dynamic>;
    final items = real['items'] as List<dynamic>;
    expect(items, isNotEmpty, reason: 'The test account needs one item');

    expect(shapeDiff(jsonDecode(cartJson([cartItem()])), real), isEmpty);
    expect(
      () => CartItem.fromJson(items.first as Map<String, dynamic>),
      returnsNormally,
    );
  });
}
```

Flutter uses the closest `flutter_test_config.dart` only, so this one replaces the shared
setup with its network guard, for this folder alone:

```dart
// test/live/flutter_test_config.dart
import 'dart:async';

/// Live tests need the network, which the shared setup blocks.
Future<void> testExecutable(FutureOr<void> Function() testMain) async =>
    testMain();
```

```yaml
# dart_test.yaml
tags:
  flow:
  golden:
  live:
    skip: Calls a real server. Run with --tags live --run-skipped
```

```bash
API_BASE=https://test.example.com API_TOKEN=... flutter test --tags live --run-skipped test/live
```

- The safety rules for a real server are in
  [strategy.md](../../flutter-test-conventions/references/strategy.md).
- Limits of `shapeDiff`: it ignores new fields and `null`, and reads only the first item
  of a list.
- When the backend publishes an OpenAPI file, compare the fixtures with that file instead;
  no server is needed.

## 4. Screen readers and large text

```dart
// test/ui/cart/cart_screen_accessibility_test.dart
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/ui/cart/cart_screen.dart';

import '../../../testing/app.dart';
import '../../../testing/fakes/fake_cart_repository.dart';
import '../../../testing/fixtures/cart.dart';

void main() {
  testWidgets('every button has a label and is large enough to tap', (
    tester,
  ) async {
    final semantics = tester.ensureSemantics();
    await tester.pumpScreen(
      CartScreen(repository: FakeCartRepository([cartItem()])),
    );
    await tester.pump();

    await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));
    await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
    await expectLater(tester, meetsGuideline(iOSTapTargetGuideline));
    await expectLater(tester, meetsGuideline(textContrastGuideline));
    semantics.dispose();
  });

  testWidgets('an item can still be removed at 200% text on a narrow phone', (
    tester,
  ) async {
    tester.view
      ..physicalSize = const Size(320, 640)
      ..devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    tester.platformDispatcher.textScaleFactorTestValue = 2;
    addTearDown(tester.platformDispatcher.clearTextScaleFactorTestValue);
    await tester.pumpScreen(
      CartScreen(
        repository: FakeCartRepository([
          cartItem(name: 'Roasted green tea with brown rice'),
        ]),
      ),
    );
    await tester.pump();

    await tester.tap(
      find.byTooltip('Remove Roasted green tea with brown rice'),
    );
    await tester.pump();

    expect(find.text('Your cart is empty'), findsOneWidget);
  });
}
```

- A `Row` or `Column` that no longer fits throws an overflow error, which fails the test. Text cut
  off by `maxLines` or a fixed height does **not**: look at such places yourself.
- Use the longest wording among the languages of the app.
- The guidelines cannot tell whether a label makes sense. Listen to the screen once with
  TalkBack or VoiceOver.

## 5. Days and time zones

A developer's computer and a CI machine often have different time zones, and so do two
people using the app. Write instants with `DateTime.utc`, and test a moment that falls on
different days in the two zones:

```dart
// test/domain/business_day_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/domain/business_day.dart';

void main() {
  test('an order just after midnight in the shop counts for the new day', () {
    final order = DateTime.utc(2026, 3, 1, 17, 30); // 00:30 on 2 March, UTC+7

    expect(businessDay(order), DateTime.utc(2026, 3, 2));
  });

  test('an order just before midnight in the shop counts for the old day', () {
    final order = DateTime.utc(2026, 3, 1, 16, 59); // 23:59 on 1 March, UTC+7

    expect(businessDay(order), DateTime.utc(2026, 3, 1));
  });
}
```

Run date tests in two zones, because `toLocal()` follows the machine:

```bash
TZ=UTC flutter test test/domain
TZ=America/New_York flutter test test/domain
```

A rule about a business day follows the time zone of the business, not that of the phone.
When a test is red in one zone only, look at the app first: it may be a real defect.

## 6. Background and return

```dart
// test/ui/cart/cart_screen_resume_test.dart
import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/ui/cart/cart_screen.dart';

import '../../../testing/app.dart';
import '../../../testing/fakes/fake_cart_repository.dart';
import '../../../testing/fixtures/cart.dart';

/// The order a phone really sends. Jumping straight to `paused` never happens.
void _leaveAndReturn(WidgetTester tester) => const [
  AppLifecycleState.inactive,
  AppLifecycleState.hidden,
  AppLifecycleState.paused,
  AppLifecycleState.hidden,
  AppLifecycleState.inactive,
  AppLifecycleState.resumed,
].forEach(tester.binding.handleAppLifecycleStateChanged);

void main() {
  testWidgets('the cart is loaded again when the app comes back', (
    tester,
  ) async {
    final repository = FakeCartRepository([cartItem(id: 'a', name: 'Tea')]);
    await tester.pumpScreen(CartScreen(repository: repository));
    await tester.pump();
    expect(find.text('Tea'), findsOneWidget);
    await repository.remove('a'); // removed on another phone meanwhile

    _leaveAndReturn(tester);
    await tester.pump();

    expect(find.text('Your cart is empty'), findsOneWidget);
  });
}
```

Only a device can show what happens when the system ends the app in the background.

## 7. The connection drops

Try three moments. The third one is where apps send twice:

| Moment | The fake server's answer |
|---|---|
| Before the request | `(_) => throw http.ClientException('offline')` |
| While waiting | A `Completer` that the test completes with an error |
| After the server did the work | Change the server's data, then throw |

```dart
// test/flows/cart_connection_lost_flow_test.dart
@Tags(['flow'])
library;

import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;

import '../../testing/app.dart';
import '../../testing/fixtures/cart.dart';
import '../../testing/fake_server.dart';
import '../../testing/robots/cart_robot.dart';

void main() {
  testWidgets('an item returns when the connection drops while removing it', (
    tester,
  ) async {
    final answer = Completer<http.Response>();
    await tester.startApp(
      routes: (server) => server
        ..on('GET', '/cart', (_) => jsonResponse(cartJson([cartItem(id: 'a')])))
        ..on('POST', '/cart/remove', (_) => answer.future),
    );
    final cart = CartRobot(tester);
    await cart.open();
    await cart.remove('Tea');

    answer.completeError(http.ClientException('connection lost'));

    await tester.waitFor(CartRobot.removeFailed);
    expect(CartRobot.item('a'), findsOneWidget);
    await tester.closeApp();
  });

  testWidgets('a removal whose answer got lost is not sent again', (
    tester,
  ) async {
    final items = [cartItem(id: 'a')];
    final server = await tester.startApp(
      routes: (server) => server
        ..on('GET', '/cart', (_) => jsonResponse(cartJson(items)))
        ..on('POST', '/cart/remove', (_) {
          items.clear(); // the server did it
          throw http.ClientException('connection lost');
        }),
    );
    final cart = CartRobot(tester);
    await cart.open();

    await cart.remove('Tea');

    await tester.waitFor(CartRobot.removeFailed);
    await tester.closeApp();
    expect(server.sent('POST', '/cart/remove'), hasLength(1));
  });
}
```

- With Dio, throw `DioException.connectionError(requestOptions: ..., reason: 'offline')` instead.
  Another exception arrives as type `unknown`, so the branch for "no internet" is never tested.
- Moving from Wi-Fi to mobile data and a weak signal need a phone.

## 8. Links from outside

```dart
// test/routing/deep_link_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/routing/deep_link.dart';

void main() {
  test('our link opens the same page with its parameters', () {
    final link = Uri.parse('https://shop.example.com/item/a?from=mail');

    expect(locationFor(link), '/item/a?from=mail');
  });

  for (final link in [
    'https://evil.example/item/a',
    'https://shop.example.com.evil.example/item/a',
    'https://shop.example.com@evil.example/item/a',
    'http://shop.example.com/item/a',
  ]) {
    test('$link is refused', () {
      expect(locationFor(Uri.parse(link)), isNull);
    });
  }
}
```

Tapping a real link in another app needs a device, once for each platform.

## 9. Permissions

Wrap the plugin in an interface of the app and fake that. People who refused are the ones
who get stuck, so test every answer:

```dart
// test/ui/photo/add_photo_screen_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/ui/photo/add_photo_screen.dart';

import '../../../testing/app.dart';

class _FakePermission implements PhotoPermission {
  _FakePermission(this._answer);

  final PhotoAccess _answer;

  @override
  Future<PhotoAccess> request() async => _answer;
}

void main() {
  for (final (answer, message) in [
    (PhotoAccess.granted, 'Choose a photo'),
    (PhotoAccess.denied, 'Allow photos to add one'),
    (PhotoAccess.permanentlyDenied, 'Turn on photos in Settings'),
  ]) {
    testWidgets('after "${answer.name}" the screen says: $message', (
      tester,
    ) async {
      await tester.pumpScreen(
        AddPhotoScreen(permission: _FakePermission(answer)),
      );

      await tester.tap(find.text('Add photo'));
      await tester.pump();

      expect(find.text(message), findsOneWidget);
    });
  }
}
```

The real dialog is a device test, see section 7 of [test-templates.md](test-templates.md).

## 10. Secrets

Check both sides: the log still helps, and the secret is not in it.

```dart
// test/data/request_log_test.dart
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/data/request_log.dart';

void main() {
  test('the log shows the request but neither token nor password', () {
    final line = describeRequest(
      'POST',
      Uri.parse('https://api.example.com/login'),
      headers: {'Authorization': 'Bearer fake-token'},
      body: {'user': 'tester', 'password': 'fake-password'},
    );

    expect(line, contains('user: tester'));
    expect(line, isNot(contains('fake-token')));
    expect(line, isNot(contains('fake-password')));
  });
}
```

| Also worth an ordinary test | Type |
|---|---|
| The token goes to secure storage, not to plain preferences | Unit |
| After signing out and signing in as someone else, nothing of the first person shows | Flow |
| A production build never points at a test server | Unit, on the config files |

A test cannot replace the rest: a scan for keys in the repository and for libraries with
known holes, and a look at the release build. [OWASP MASVS](https://mas.owasp.org/MASVS/)
is the list to work through.

## 11. Performance

Only a **profile** build on a **real phone** gives numbers that mean something, preferably
the slowest phone the app supports. Debug builds and simulators do not. Give the list
enough items to scroll. This is a measurement, not a test: it checks nothing itself (so AT-04 and
AT-21 do not apply), and someone compares the numbers.

```dart
// integration_test/perf/cart_scroll_test.dart
@Tags(['perf'])
library;

import 'package:flutter/widgets.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';

import '../../testing/app.dart';
import '../../testing/fake_server.dart';
import '../../testing/fixtures/cart.dart';
import '../../testing/robots/cart_robot.dart';

void main() {
  final binding = IntegrationTestWidgetsFlutterBinding.ensureInitialized()
    // Draw every frame, as for a person. By default only pumped frames count.
    ..framePolicy = LiveTestWidgetsFlutterBindingFramePolicy.fullyLive;

  testWidgets('scrolling a cart with 200 items', (tester) async {
    final items = [for (var i = 0; i < 200; i++) cartItem(id: '$i')];
    await tester.startApp(
      routes: (server) =>
          server.on('GET', '/cart', (_) => jsonResponse(cartJson(items))),
    );
    await CartRobot(tester).open();

    await binding.traceAction(
      () async {
        for (var i = 0; i < 5; i++) {
          await tester.fling(
            find.byType(Scrollable),
            const Offset(0, -500),
            3000,
          );
          await tester.pumpAndSettle();
        }
      },
      streams: ['Dart', 'Embedder'],
      reportKey: 'cart_scroll',
    );
  });
}
```

```dart
// test_driver/perf_driver.dart
import 'package:flutter_driver/flutter_driver.dart' as driver;
import 'package:integration_test/integration_test_driver.dart';

Future<void> main() => integrationDriver(
  responseDataCallback: (data) async {
    final timeline = driver.Timeline.fromJson(
      data!['cart_scroll'] as Map<String, dynamic>,
    );
    await driver.TimelineSummary.summarize(
      timeline,
    ).writeTimelineToFile('cart_scroll', pretty: true);
  },
);
```

```bash
flutter pub add 'dev:flutter_driver:{"sdk":"flutter"}'
flutter drive --profile --endless-trace-buffer -d <phone> \
  --driver=test_driver/perf_driver.dart \
  --target=integration_test/perf/cart_scroll_test.dart
```

- Read `missed_frame_build_budget_count` and `90th_percentile_frame_build_time_millis` in
  `build/cart_scroll.timeline_summary.json`. A frame has about 16 ms on a 60 Hz screen,
  half of it for building.
- Look at `frame_count` first: about 60 for each second of scrolling on a 60 Hz screen. Far fewer
  means that part of the recording is missing, and then the other numbers mean nothing. Without
  `--endless-trace-buffer` only the last moment is kept.
- Declare the tag `perf` in `dart_test.yaml`, and leave it out of the normal run on devices:
  `flutter test integration_test --exclude-tags perf -d <device>`.
- `pumpAndSettle` is right here: the fling must end, and the screen has no endless animation.
- One number says little. Repeat the run and compare with the last release, every night or
  before a release, not on every change.
