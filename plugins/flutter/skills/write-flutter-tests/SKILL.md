---
name: write-flutter-tests
description: Write Flutter unit, widget, flow or on-device tests that fail when the behavior breaks. Use when asked to add, extend or fix automated tests in a Flutter app, including robots, fakes and fixtures.
---

# Write Flutter tests

1. Study the existing setup: test folders, harness, robots, fakes, mocking library, and any project test skill. Reuse them; do not introduce a second pattern.
2. State the behavior in one sentence, "doing A shows B", taken from the requirement or the test case. If you cannot, ask before writing. When the app differs from the requirement, note the difference; do not bend the expected result to the app.
3. Pick the lowest level that proves that sentence (AT-01).
4. Write three parts: arrange, act, assert (AT-10). Keep the data that decides the result in the test body (AT-12). For plain Dart logic, follow the `dart-testing` skill as well.
5. Add the failure path when the behavior has one (AT-02).
6. Break the app in one place and see the test fail, as described in [break-the-app.md](../flutter-test-conventions/references/break-the-app.md). Always do this for tests about "nothing happens", limits, timers and writes.
7. Run `dart format` and `flutter analyze`, then run the test three times in random order; all three must pass: `flutter test --test-randomize-ordering-seed random <file>`.
8. Report what is covered, what was broken in step 6 and the result, and any behavior you could not test and why.

Follow the rules in the `flutter-test-conventions` skill.
