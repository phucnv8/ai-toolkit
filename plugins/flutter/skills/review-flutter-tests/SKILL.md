---
name: review-flutter-tests
description: Review Flutter test code for tests that cannot fail, flakiness, wrong expectations and poor structure, with evidence from running them. Use when asked to review tests in a diff or merge request, or whether a test really catches bugs or is flaky.
---

# Review Flutter tests

Review only new or changed lines; list older problems separately. Do not edit files, switch the open branch or post comments unless the user asks. If this session wrote the tests, hand the review to a subagent that has not seen the work.

1. **Compile and run first.** In a temporary copy of the change (see [break-the-app.md](../flutter-test-conventions/references/break-the-app.md)), run `flutter analyze` on the test folders and run the changed tests. A file that does not compile, or a test that fails while the app is right, is the most serious finding and is easy to miss by reading; report it as `block`, with `-` as the rule. Look at the number of tests run, not only at "passed". If you cannot run anything, say so in the report.
2. **Scan.** The script prints each test file, the rules that apply and the lines worth a look. A printed line is not a finding yet, and a file without printed lines still has to be read. Run it from the root of the project under review; add `--config <file>` when the project skill has one:
   ```bash
   python3 "${CLAUDE_SKILL_DIR}/scripts/at_scan.py" --base <target branch> --head <commit>
   ```
3. **Compare with the test cases**, when the project keeps a list. For each test with a case ID, compare every step, the data and the expected result. With a CSV list, `--config <file> --cases <file.csv>` prints the case next to the test. If the list is not available, report "not compared with the test cases".
4. **Read each test**, starting with "Catch real defects" and "Same answer every run". Answer in one sentence which `expect` fails if the behavior is removed. Open the app code to answer; do not guess from the name. When the change also touches the app, compare it with the table at the top of [special-tests.md](../write-flutter-tests/references/special-tests.md): a changed table of the local database without an upgrade test is `block` (AT-02), and so is a missing failure path that AT-02 names, such as no connection. Name gaps that no rule covers in one closing line. Leave out what the project skill lists as not done yet.
5. **Break the app** for the most doubtful tests and the most important journeys. If you cannot run it, write "from reading, not run" as the evidence.
6. **Report** in one table, most serious first, then three lines: files read, what was broken and the result, what could not be checked.

   | Level | Rule | File and line | What goes wrong | Fix | Evidence |
   |---|---|---|---|---|---|
   | `should` | AT-07 | `x_flow_test.dart:219` | The app sends the order one second late and the test stays green | Close the app before counting requests | Run |

Leave out a finding when you cannot name a concrete way it fails, when no rule covers it (apart from tests that do not compile or run), or when the line was not changed. Collect project-wide matters (CI, devices, coverage, comparing fixtures with the real server) in one closing line; judge them by [strategy.md](../flutter-test-conventions/references/strategy.md). If the change is too large to read in full, say which files you read; start with writes, sign-in and "nothing happens" checks.

Judge by the rules and levels in the `flutter-test-conventions` skill.
