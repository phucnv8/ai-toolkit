# Test architecture: where each file goes

If the project already has one consistent layout, follow it and do not move files
unless asked. Use this file for a project without a layout, or for what its layout
does not cover.

## Folder tree

```text
<package>/
├── lib/
│   ├── main.dart                     only calls runApp
│   ├── app.dart                      the whole app; outside parts come in by constructor
│   ├── data/cart_repository.dart
│   └── ui/cart/cart_screen.dart
├── test/                             runs on the computer, fast
│   ├── flutter_test_config.dart      shared setup, run by Flutter itself
│   ├── data/cart_repository_test.dart        <- same path as in lib/
│   ├── ui/cart/cart_screen_test.dart         <- same path as in lib/
│   ├── ui/widgets/goldens/                   golden images, next to the test
│   ├── flows/remove_from_cart_flow_test.dart journeys across screens
│   ├── live/cart_contract_test.dart          calls the real server, skipped by default
│   └── testing/fake_server_test.dart         tests of the shared tools
├── testing/                          shared tools, no _test.dart files
│   ├── app.dart                      show a screen, start the app, wait helpers
│   ├── fake_server.dart, network_guard.dart
│   ├── fakes/                        a fake for each interface
│   ├── fixtures/                     sample data
│   └── robots/                       one robot per screen
├── integration_test/                 runs on a phone or simulator
│   └── perf/                         measurements, on a real phone only
├── patrol_test/                      same, when the test must touch the system UI
├── test_driver/                      saves the numbers of `integration_test/perf/`
└── dart_test.yaml                    declares the tags
```

## Where does a test go

A comparison with the real server goes in `test/live/`, a measurement of speed in
`integration_test/perf/`. For everything else, answer in order and stop at the first "yes":

| Question | Folder | File name |
|---|---|---|
| 1. Can only a device prove it? (permission dialog, camera, notifications, a real plugin) | `integration_test/`; `patrol_test/` when it must touch the system UI | `<what is checked>_test.dart` |
| 2. Does the behavior cross two screens or more, or need several features together? | `test/flows/` | `<journey>_flow_test.dart` |
| 3. Does the behavior belong to one file in `lib/`? | `test/`, **same path** as that file | `<file name>_test.dart` |
| 4. Do a few files produce it together? | With the file that callers use | `<that file name>_test.dart` |

Example for question 3: `lib/ui/cart/cart_screen.dart` → `test/ui/cart/cart_screen_test.dart`.
With code in `lib/src/`, dropping `src` or keeping it are both fine; use one way everywhere.

One requirement often holds several behaviors. Split it and ask the table about **each**
sentence. Example: "Save sends the name without spaces, once, and the new note is first":

| Sentence | Where |
|---|---|
| The name is sent without spaces at both ends | Repository test |
| The new note is first in the list | State class test |
| Tapping Save twice sends once | Test of the edit screen |
| After saving, the list shows with the new note | Flow test, one for the main path |

- Split a long test file by behavior and keep the parts side by side:
  `cart_screen_empty_test.dart`, `cart_screen_remove_test.dart`.
- No `test/unit/` or `test/widget/`. From a code file one should be able to guess the
  test file, and the other way round. To run one type only, use a tag or `flows/`.

## Where does everything else go

| What | Where |
|---|---|
| A helper or fake used by one test file | In that file, with a leading `_` |
| Used by two test files or more | `testing/`, with its own test when it has logic (AT-28) |
| A test of a shared tool | `test/testing/` |
| Sample data | `testing/fixtures/`, written in Dart. A test on a phone cannot read a JSON file that is on the computer |
| Sample data that decides the result of one test | In the body of that test (AT-12) |

`testing/` is outside `test/` because `test/` and `integration_test/` both use it. A
project that already has `test/helpers/` or `test/support/` keeps it; do not add a
second place.

## Each part of the app: what to check, what stays real, what is faked

Order of preference: **real object → hand-written fake → mock**. Use the real object when
it is fast, stable and easy to create. A fake is a working version of the interface. Use
a mock only when the call itself is what must be checked.

| Part of the app | Check | Keep real | Fake |
|---|---|---|---|
| Plain logic, models | Input → output, values at the limits | Everything | The clock, if used |
| API client, repository | What is sent, how JSON is read, what an error becomes | The class and its JSON parsing | The server |
| State class (ViewModel, Cubit...) | State after each action, also after an error | The class and the logic below it | The repository |
| Screen, widget | What the user sees and what a tap does | The screen and its state class | The repository |
| Journey | The parts work together | The whole app | Server, plugins, clock |
| On a device | Only what a device has | The app and the plugin under test | The server |

A class that only forwards calls needs no test of its own; the class that calls it covers it.

## How many of each

Many unit and widget tests, few flow tests, very few tests on a device. No fixed ratio.
Check a behavior in depth at **one** level: error paths at a low level, the main path and
the connections between parts in flow tests. When a flow test goes red and no smaller test
does, add a smaller test for that defect.

## What the app must allow

Without these openings a test cannot be set up, however well it is written:

1. `main.dart` only creates the real objects and calls `runApp`. The app is another widget.
2. The HTTP client, device storage and plugins come in by constructor or DI; they are not created in the middle of the code.
3. The time is read with `clock.now()` from `package:clock`, not `DateTime.now()`.
4. A screen does not call the network itself; it goes through an interface that can be replaced.

When an opening is missing, report it and change the app separately from the test.

## Several packages

- A test lives in the package that contains the code it checks.
- Flow tests live in the app package, the only place that sees all features.
- The owner of the real class writes the fake. When several packages need it, make a
  package for tests only (for example `cart_testing`) and list it in `dev_dependencies`.
  Other packages cannot import the `testing/` or `test/` folder of this one.

## Why this layout

| Decision | Basis | Confidence |
|---|---|---|
| Tests in `test/`, names end in `_test.dart`; device tests in `integration_test/` | [Dart package layout](https://dart.dev/tools/pub/package-layout) | ●●● |
| Same path as `lib/` | No official page requires it. Test files at the exact path, counted on 2026-12-31: [Compass](https://github.com/flutter/samples/tree/main/compass_app/app) 19/25, [flutter_todos](https://github.com/felangel/bloc/tree/master/examples/flutter_todos) 18/19, [News Toolkit](https://github.com/flutter/news_toolkit) 97/100 | ●●● |
| `testing/` at the package root | Done by Compass, the official sample app. Bloc and VGV use `test/helpers/` | ●● |
| `test/flows/` | No source names this folder. Chosen because a journey belongs to no single file in `lib/` | ● |
| `test/live/` | No source names this folder. A folder of its own can have its own `flutter_test_config.dart`, without the network guard | ● |
| `patrol_test/` | [Default of Patrol since version 4](https://patrol.leancode.co/documentation) | ●●● |
| Real → fake → mock | [Google](https://abseil.io/resources/swe-book/html/ch13.html), [Android](https://developer.android.com/training/testing/fundamentals/test-doubles), [Flutter](https://docs.flutter.dev/app-architecture/recommendations) | ●●● |
| A screen is tested with its real state class | [Flutter](https://docs.flutter.dev/app-architecture/case-study/testing). VGV mocks the state class | ●● |
| The owner of the real class writes the fake | [Google](https://abseil.io/resources/swe-book/html/ch13.html) | ●● |

●●● two or more independent sources, ●● one source, ● our own choice.

Shared libraries are a fair exception: `flutter` and `go_router` arrange many tests by
behavior, because one behavior of a library often spans several files.
