---
name: write-flutter-tests
description: Write Flutter unit, widget, golden, flow or on-device tests that fail when the behavior breaks, with a code template for each type (also database upgrades, accessibility, time zones, lost connection, deep links, permissions, performance, comparison with the real API) and a test harness to build from scratch. Use when asked to add, extend or fix automated tests in a Flutter app, or to set up robots, fakes, fixtures, a fake server or a network guard.
---

# Write Flutter tests

1. Study the existing setup: test folders, harness, robots, fakes, mocking library, and any project test skill. Reuse them; do not introduce a second pattern.
2. State the behavior in one sentence, "doing A shows B", taken from the requirement or the test case. Split a long requirement, one sentence for each behavior. If you cannot, ask before writing. When the app differs from the requirement, note the difference; do not bend the expected result to the app.
3. Pick the lowest level that proves that sentence (AT-01), then the folder and file name, with [architecture.md](../flutter-test-conventions/references/architecture.md).
4. When a shared tool is missing (fake server, network guard, wait helper, robot), build only that one from [test-harness.md](references/test-harness.md).
5. Start from the template for that type in [test-templates.md](references/test-templates.md): arrange, act, assert (AT-10). Keep the data that decides the result in the test body (AT-12). The table at the top of [special-tests.md](references/special-tests.md) says when a change needs a special kind of test. For plain Dart logic, follow the `dart-testing` skill of the `dart` plugin as well, when it is installed.
6. Add the failure path when the behavior has one (AT-02). For anything that sends, include a connection that drops while waiting.
7. Break the app in one place and see the test fail, as described in [break-the-app.md](../flutter-test-conventions/references/break-the-app.md). Always do this for tests about "nothing happens", limits, timers and writes.
8. Run `dart format` and `flutter analyze`, then run the test several times in random order (three is our own default); every run must pass: `flutter test --test-randomize-ordering-seed random <file>`.
9. Scan the new files. Fix each printed line, or write the reason next to it in the code. Add `--config <file>` when the project skill has one:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/../review-flutter-tests/scripts/at_scan.py" --paths <new files>
   ```
10. Report what is covered, what was broken in step 7 and the result, and any behavior you could not test and why.

Follow the rules in the `flutter-test-conventions` skill.
