---
name: dart-testing
description: Write and run Dart unit tests with package:test, including mocking and async testing. Use when asked to add tests, improve coverage or fix failing tests in Dart code.
---

# Dart testing

1. Find the existing test setup: `test/` mirrors `lib/` (`lib/a/b.dart` is tested by `test/a/b_test.dart`). Match the mocking library already in `pubspec.yaml` (mocktail or mockito); do not add a second one.
2. Write tests in `group`/`test` blocks named by behavior ("returns empty list when no items"), using arrange-act-assert.
3. Test public behavior, not private implementation. Inject dependencies through constructors so they can be replaced with fakes or mocks.
4. For async code, `await` results or use `expectLater` with stream matchers (`emitsInOrder`); never use arbitrary `Future.delayed` waits.
5. Cover: the happy path, an empty or boundary input, and a failure path for each public function.
6. Run `dart test` (or `flutter test` in a Flutter package) and `dart analyze`; fix until green.
7. Report what was covered and any behavior you could not test and why.
