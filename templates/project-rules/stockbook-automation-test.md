---
paths:
  - "test/**"
  - "patrol_test/**"
  - "integration_test/**"
  - "modules/*/test/**"
---

# Test code in StockBook

Before writing, editing or reviewing a test, load two skills:

1. `flutter-test-conventions`: the shared rules AT-01 to AT-31, true for every
   Flutter project.
2. `stockbook-test-conventions`: StockBook names, folders, case IDs and commands.

Then follow `write-flutter-tests` to write, or `review-flutter-tests` to review. When
a skill is missing, say so; do not rewrite the rules from memory.

StockBook points that are easy to miss:

- Call `await flow.finish()` before counting requests or checking that none was sent (AT-07).
- A test that carries a `case_key` matches its row in `cases.csv` (AT-09).
- Never uninstall `RealNetworkGuard` or set `HttpOverrides.global`, except in the
  guard's own test (AT-19).
- A skipped test shows its reason in the format given in the skill (AT-20).
- The harness core changes in its own MR; robots and fixtures may change with the tests.
