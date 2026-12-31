# Build the test harness from scratch

The harness is the shared code in `testing/`. The code below is for a cart app named
`shop`; rename to suit the project. If the project has a harness, use that one.

## What to build when

Build a part when a test needs it. Everything runs after each step.

| When writing | Needed |
|---|---|
| The first test | Step 1 |
| The first test of a state class | Step 2 |
| The first widget test | `pumpScreen` in step 4 |
| The first test that calls the API | Step 3 |
| The first flow test | Steps 4 and 5 |

Packages: `flutter pub add clock` and
`flutter pub add dev:fake_async 'dev:integration_test:{"sdk":"flutter"}'`. An app that
uses Dio also needs `dev:http`, because the fake server uses its types.

## Step 1. Shared setup for every test

Flutter looks for this file from the folder of the test file upwards and uses only the
closest one. So it does not apply to `integration_test/`.

```dart
// test/flutter_test_config.dart
import 'dart:async';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

import '../testing/network_guard.dart';

/// Flutter runs this around every test file in this folder and below.
Future<void> testExecutable(FutureOr<void> Function() testMain) async {
  // A tap that misses its target fails the test instead of printing a warning.
  WidgetController.hitTestWarningShouldBeFatal = true;

  // The binding installs its own HttpOverrides, so start it first.
  TestWidgetsFlutterBinding.ensureInitialized();
  final guard = NetworkGuard();
  setUp(() => HttpOverrides.global = guard);
  tearDown(guard.expectNoAttempts);

  await testMain();
}
```

```dart
// testing/network_guard.dart
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

/// Refuses every real HTTP connection and remembers it.
class NetworkGuard extends HttpOverrides {
  final List<String> _attempts = [];

  @override
  HttpClient createHttpClient(SecurityContext? context) =>
      _RefusingClient(_attempts);

  /// Refusing is not enough: the app may catch the error and carry on.
  void expectNoAttempts() {
    final attempts = [..._attempts];
    _attempts.clear();
    expect(attempts, isEmpty, reason: 'The test reached for the real network');
  }
}

class _RefusingClient implements HttpClient {
  _RefusingClient(this._attempts);

  final List<String> _attempts;

  @override
  Future<HttpClientRequest> openUrl(String method, Uri url) async {
    _attempts.add('$method $url');
    throw SocketException('Real network is off in tests: $method $url');
  }

  @override
  Future<HttpClientRequest> getUrl(Uri url) => openUrl('GET', url);

  @override
  void close({bool force = false}) {}

  @override
  dynamic noSuchMethod(Invocation invocation) =>
      invocation.isSetter ? null : super.noSuchMethod(invocation);
}
```

- `hitTestWarningShouldBeFatal` turns every missed tap into a failure (AT-08). Flutter's
  own tests switch it on too.
- The guard is checked after **every** test, so no file has to remember it (AT-19).
- By default Flutter answers every request in a widget test with a 400 and says nothing.
  When the app swallows that error, the test stays green. This guard turns it red.
- `Image.network` is blocked too. For a screen with network images, pass in a fake image
  provider.

```yaml
# dart_test.yaml
tags:
  flow:
  golden:
```

Tests that call a real server get a tag of their own, see section 3 of
[special-tests.md](special-tests.md).

## Step 2. Fakes and sample data

A hand-written fake works like the real class and has a switch to make it fail:

```dart
// testing/fakes/fake_cart_repository.dart
import 'package:shop/data/cart_repository.dart';
import 'package:shop/domain/cart_item.dart';

class FakeCartRepository implements CartRepository {
  FakeCartRepository([List<CartItem> items = const []]) : _items = [...items];

  final List<CartItem> _items;

  /// While true, every call fails the way the real one does.
  bool failing = false;

  @override
  Future<List<CartItem>> load() async {
    if (failing) throw CartException();
    return [..._items];
  }

  @override
  Future<void> remove(String id) async {
    if (failing) throw CartException();
    _items.removeWhere((item) => item.id == id);
  }
}
```

Sample data comes from functions with valid defaults. A test passes only what it is about:

```dart
// testing/fixtures/cart.dart
import 'dart:convert';

import 'package:shop/domain/cart_item.dart';

/// A valid item. Pass only what the test is about.
CartItem cartItem({
  String id = 'item-1',
  String name = 'Tea',
  int price = 10,
}) => CartItem(id: id, name: name, price: price);

/// Body of `GET /cart`, as in the API document (checked 2026-12-31).
String cartJson(List<CartItem> items) => jsonEncode({
  'items': [
    for (final item in items)
      {'id': item.id, 'name': item.name, 'price': item.price},
  ],
});
```

## Step 3. The fake server

```dart
// testing/fake_server.dart
import 'dart:async';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

typedef Respond = FutureOr<http.Response> Function(http.Request request);

/// A JSON answer. Without the charset, `http.Response` refuses any character
/// outside Latin-1, such as "抹" or an emoji.
http.Response jsonResponse(String body, {int status = 200}) => http.Response(
  body,
  status,
  headers: {'content-type': 'application/json; charset=utf-8'},
);

/// Answers HTTP calls in memory and records them.
///
/// A call to another host or without a route gets a 501 and is remembered, so the test fails even
/// when the app swallows the error.
class FakeServer {
  FakeServer({this.host = 'api.example.com'});

  final String host;
  final Map<String, Respond> _routes = {};
  final List<http.Request> _requests = [];
  final List<String> _unexpected = [];

  late final http.Client client = MockClient(handle);

  /// Registers an answer. A later call for the same route replaces it.
  void on(String method, String path, Respond respond) =>
      _routes['$method $path'] = respond;

  List<http.Request> sent(String method, String path) => [
    for (final request in _requests)
      if (request.method == method && request.url.path == path) request,
  ];

  Future<http.Response> handle(http.Request request) async {
    _requests.add(request);
    final route = '${request.method} ${request.url.path}';
    final respond = request.url.host == host ? _routes[route] : null;
    if (respond == null) {
      _unexpected.add('${request.method} ${request.url}');
      return http.Response('No route for $route', 501);
    }
    return respond(request);
  }

  void expectNoUnexpectedRequests() => expect(
    _unexpected,
    isEmpty,
    reason: 'The app called routes the test did not register',
  );
}
```

- An unknown route or another host fails the test, even when the app swallows the error
  (AT-26).
- Always answer with `jsonResponse`. `http.Response('Matcha 抹茶', 200)` throws, because its
  default allows Latin-1 characters only.
- When the requirement is about parameters, check them in the function that answers, for
  example return a 400 when `page` is missing. The screen then shows the defect.

An app that uses Dio needs this adapter. Pass
`Dio()..httpClientAdapter = FakeServerAdapter(server)` to the app instead of `server.client`:

```dart
// testing/fake_server_dio.dart
import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:http/http.dart' as http;

import 'fake_server.dart';

/// Lets an app that uses Dio talk to the same [FakeServer]:
/// `dio.httpClientAdapter = FakeServerAdapter(server);`
class FakeServerAdapter implements HttpClientAdapter {
  FakeServerAdapter(this._server);

  final FakeServer _server;

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? requestStream,
    Future<void>? cancelFuture,
  ) async {
    final body = <int>[];
    if (requestStream != null) await requestStream.forEach(body.addAll);
    final request = http.Request(options.method, options.uri)..bodyBytes = body;
    options.headers.forEach((name, value) => request.headers[name] = '$value');
    final response = await _server.handle(request);
    return ResponseBody.fromBytes(
      response.bodyBytes,
      response.statusCode,
      headers: {
        for (final header in response.headers.entries)
          header.key: [header.value],
      },
    );
  }

  @override
  void close({bool force = false}) {}
}
```

## Step 4. Start the app, and wait

```dart
// testing/app.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shop/app.dart';

import 'fake_server.dart';

extension AppTester on WidgetTester {
  /// Shows one screen with what every screen needs around it.
  Future<void> pumpScreen(Widget screen) =>
      pumpWidget(MaterialApp(home: screen));

  /// Starts the whole app against a [FakeServer].
  Future<FakeServer> startApp({
    required void Function(FakeServer server) routes,
  }) async {
    final server = FakeServer();
    routes(server);
    addTearDown(server.expectNoUnexpectedRequests);
    await pumpWidget(ShopApp(httpClient: server.client));
    return server;
  }

  /// Lets pending work finish, then removes the app. Count requests after this.
  Future<void> closeApp() async {
    await pump(const Duration(seconds: 5));
    await pumpWidget(const SizedBox());
  }

  /// Taps once the target can receive the tap. During a page transition a
  /// button already exists but is still off screen.
  Future<void> tapWhenReady(Finder finder) async {
    await waitFor(finder.hitTestable());
    await tap(finder);
    await pump();
  }

  /// Pumps until [finder] matches. Fails after [timeout].
  Future<void> waitFor(
    Finder finder, {
    Duration timeout = const Duration(seconds: 10),
  }) async {
    const step = Duration(milliseconds: 50);
    for (var waited = Duration.zero; waited < timeout; waited += step) {
      if (any(finder)) return;
      await pump(step);
    }
    final texts = widgetList<Text>(find.byType(Text)).map((text) => text.data);
    fail('Waited $timeout for $finder. Texts on screen: ${texts.toList()}');
  }
}
```

- `pumpScreen` is the only place that adds the theme, translations and providers. No test
  writes its own `MaterialApp`.
- `startApp` starts the real app and replaces only the server. Replace plugins here too.
- `tapWhenReady` waits until the button **can be tapped**, not only until it exists. While
  a page slides in, its button is in the widget tree but still outside the screen.

## Step 5. Robots

```dart
// testing/robots/cart_robot.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import '../app.dart';

/// What a person can do and see on the cart screen.
class CartRobot {
  const CartRobot(this._tester);

  final WidgetTester _tester;

  static final Finder removeFailed = find.text('Could not remove the item');

  static Finder item(String id) => find.byKey(ValueKey('cart-item-$id'));

  Future<void> open() async {
    await _tester.tapWhenReady(find.byKey(const Key('open-cart')));
    await _tester.waitFor(find.widgetWithText(AppBar, 'Cart'));
  }

  Future<void> remove(String name) =>
      _tester.tapWhenReady(find.byTooltip('Remove $name'));
}
```

- One robot per screen. Only the robot knows the keys and the words on buttons (AT-22).
- Name a method after what the user does: `remove('Tea')`, not `tapDeleteIcon()`.
- After opening a screen, the robot waits until that screen shows before it returns.
- No business checks in a robot (AT-24).

The robot takes a `WidgetTester`, so `integration_test/` can use it as it is, and Patrol
can through `$.tester`.

## Step 6. Tests of the harness

A wrong harness makes every green test worthless (AT-28). Check that it **can fail**:

```dart
// test/testing/fake_server_test.dart
import 'package:flutter_test/flutter_test.dart';

import '../../testing/fake_server.dart';

final Uri _cart = Uri.parse('https://api.example.com/cart');

void main() {
  group('FakeServer', () {
    test('answers a registered route and records the call', () async {
      final server = FakeServer()
        ..on('GET', '/cart', (_) => jsonResponse('"Matcha 抹茶"'));

      final response = await server.client.get(_cart);

      expect(response.body, '"Matcha 抹茶"');
      expect(server.sent('GET', '/cart'), hasLength(1));
    });

    for (final url in [
      'https://api.example.com/unknown',
      'https://other.example.com/cart',
    ]) {
      test('fails the test after a call to $url', () async {
        final server = FakeServer()
          ..on('GET', '/cart', (_) => jsonResponse('{}'));

        await server.client.get(Uri.parse(url));

        expect(server.expectNoUnexpectedRequests, throwsA(isA<TestFailure>()));
      });
    }
  });
}
```

```dart
// test/testing/network_guard_test.dart
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;

import '../../testing/network_guard.dart';

void main() {
  test('NetworkGuard refuses a real call and reports it', () async {
    final guard = NetworkGuard();

    await HttpOverrides.runWithHttpOverrides(() async {
      await expectLater(
        http.get(Uri.parse('https://example.com')),
        throwsA(isA<Exception>()),
      );
    }, guard);

    expect(guard.expectNoAttempts, throwsA(isA<TestFailure>()));
  });
}
```

```dart
// test/testing/app_test.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

import '../../testing/app.dart';

void main() {
  testWidgets('waitFor fails with the texts on screen after the timeout', (
    tester,
  ) async {
    await tester.pumpScreen(const Text('Home'));

    // The closure matters: without it Flutter reports a guarded function conflict.
    await expectLater(
      () => tester.waitFor(
        find.text('Cart'),
        timeout: const Duration(milliseconds: 200),
      ),
      throwsA(
        isA<TestFailure>().having(
          (e) => e.message,
          'message',
          contains('Home'),
        ),
      ),
    );
  });

  testWidgets('tapWhenReady waits until the button is on screen', (
    tester,
  ) async {
    var taps = 0;
    await tester.pumpScreen(
      TweenAnimationBuilder(
        tween: Tween(begin: const Offset(2000, 0), end: Offset.zero),
        duration: const Duration(milliseconds: 300),
        builder: (_, offset, child) =>
            Transform.translate(offset: offset, child: child),
        child: Center(
          child: TextButton(onPressed: () => taps++, child: const Text('Buy')),
        ),
      ),
    );

    await tester.tapWhenReady(find.text('Buy'));

    expect(taps, 1);
  });
}
```

With the Dio adapter:

```dart
// test/testing/fake_server_dio_test.dart
import 'dart:convert';

import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';

import '../../testing/fake_server.dart';
import '../../testing/fake_server_dio.dart';

void main() {
  late FakeServer server;
  late Dio dio;

  setUp(() {
    server = FakeServer();
    dio = Dio(BaseOptions(baseUrl: 'https://api.example.com'))
      ..httpClientAdapter = FakeServerAdapter(server);
  });

  test('Dio reads the answer and the server sees the body', () async {
    server.on(
      'POST',
      '/a',
      (_) => jsonResponse('{"ok": true, "name": "Matcha 抹茶"}'),
    );
    final response = await dio.post<Map<String, dynamic>>(
      '/a',
      data: {'id': 1},
      options: Options(headers: {'authorization': 'Bearer t'}),
    );
    expect(response.data, {'ok': true, 'name': 'Matcha 抹茶'});
    expect(jsonDecode(server.sent('POST', '/a').single.body), {'id': 1});
    expect(
      server.sent('POST', '/a').single.headers['authorization'],
      'Bearer t',
    );
  });

  test('a 500 becomes a DioException', () async {
    server.on('GET', '/a', (_) => jsonResponse('', status: 500));
    await expectLater(dio.get<void>('/a'), throwsA(isA<DioException>()));
  });

  test('an unknown route fails the test', () async {
    await expectLater(dio.get<void>('/b'), throwsA(isA<DioException>()));
    expect(server.expectNoUnexpectedRequests, throwsA(isA<TestFailure>()));
  });
}
```

## What to run when

| When | Command |
|---|---|
| While writing | `flutter test <file>` |
| Every change, on CI | `flutter test --test-randomize-ordering-seed random --exclude-tags golden` |
| Goldens | `flutter test --tags golden`, always on the same kind of machine. Fonts and drawing differ between systems |
| Before a release, or every night | `flutter test integration_test -d <device>`; add `--exclude-tags perf` when there are measurements in `integration_test/perf/` |
