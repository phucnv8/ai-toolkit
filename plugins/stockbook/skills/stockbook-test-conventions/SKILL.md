---
name: stockbook-test-conventions
description: What is specific to StockBook when writing or reviewing Flutter test code - the harness (JourneyHarness, FlowSession, FixtureBackend, UiDriver), test folders per module, QE case keys, skip format, severity names, scan config and commands. Use together with flutter-test-conventions, which holds the shared rules AT-01 to AT-31, whenever test code in this repository is written, edited or reviewed. Not for choosing QE cases or building the RTM (qe-case-tests) or updating golden images (golden-tests).
allowed-tools: Read, Grep, Glob, Edit, Write, Bash
---

# StockBook test conventions

**Read `flutter-test-conventions` first.** It holds the shared rules, the
architecture and the test types. This file only adds what is specific to StockBook,
under the same `AT-xx` IDs. A rule that is not mentioned here applies unchanged.

| To do | Shared skill |
|---|---|
| Know the rules and where a test goes | `flutter-test-conventions` |
| Write a test | `write-flutter-tests` |
| Review a test | `review-flutter-tests` |

When one of them is missing, tell the user; do not rewrite the rules from memory.

Before adding a line here, apply the test in the shared `project-layer.md`: a sentence
that is also true in another Flutter project belongs in the shared skills, and those
never name StockBook.

Words used below: MR is a GitLab merge request, QE is the QA team, and the RTM is the
table that links each QE case to its test result.

## Other skills in this repository

They are written in Vietnamese.

| Work | Skill |
|---|---|
| Choosing QE cases, `case_key`, RTM, quarantine, test MRs | `qe-case-tests` |
| Review modes and the review report | `stockbook-review` |
| Libraries, patterns per layer, Definition of Done | `flutter-testing` |
| Golden images | `golden-tests` |

Some of these are missing on some branches, and so is the harness. Check with
`ls .claude/skills test/support`. Without `test/support`, do not build a harness from
the shared `test-harness.md`: tell the user which branch has it, and report the part
that needs it as "not checked".

## Names

| Shared rules say | StockBook |
|---|---|
| Harness | `test/support/**`, `tool/sbt`, `tool/sbt_fixtures.py`, `tool/tc.py` |
| Start the app | `FlowSession` in flow tests, `startJourney` on a device; both use `JourneyHarness` and a `Scenario` |
| Close the app | `await flow.finish()` |
| Driver | `UiDriver` |
| Robots | `test/support/robots/` |
| Wait helper | `waitFor`, `waitUntil`, `waitUntilGone`; for a request: `waitForRequest`, an extension in `test/support/net/backend_waits.dart` |
| Fake server | `FixtureBackend`: `expectRequest`, `requestsMatching`, `expectNoUnmatchedRequests`; read a body with `jsonBody` |
| Network guard | `RealNetworkGuard`, read through `harness.realConnectionAttempts` |
| Fixtures | `test/fixtures/http/<domain>/`, with a row in `ROUTES.md` there. Older ones are in `<usxx>/` folders |
| Case ID, list of cases | `case_key`; `cases.csv` under `test/testcases/` |
| State class | Cubit |
| Mocks | `mocktail`, with a private `_Mock...` class in the test file |

## Folders

The questions in the shared `architecture.md` decide where a test goes. These are the
StockBook folders for new files; older tests of a module may sit directly under `test/`.

| Shared layout | StockBook |
|---|---|
| `test/`, same path as `lib/` | `modules/<m>/test/src/`, same path as `lib/src/` |
| Small test for a QE case | `modules/<m>/test/qe/<usxx>_<topic>_test.dart` |
| `test/flows/` | `test/flows/<usxx>/` at the repository root; directly in `test/flows/` when the journey belongs to no story |
| `testing/` | `test/support/` at the root; `modules/<m>/test/support/` for one module |
| `test/testing/`, tests of the shared tools | Next to the tool, such as `test/support/net/fixture_backend_test.dart` |
| On-device tests | `patrol_test/` |

- The hook `require-test.sh` blocks a new code file without its mirrored test, apart from
  barrels, `di/` and `routes/`. It also applies to a class that only forwards calls.
- Search for the `case_key` and the screen first. Extend the existing file when it
  already covers the journey.

## Files to copy the style from

Open one of the same type before writing. On a branch without the file, use
`git show origin/test/report:<file>`.

| Type | File | Do not copy |
|---|---|---|
| Use case | `modules/auth/test/src/domain/usecases/authenticate_with_sso_test.dart` | The email address; use `@stockbook.test` |
| Repository | `modules/compose/test/data/repositories/topic_repository_impl_test.dart` | The folder; new files go under `test/src/` |
| Cubit, with a clock and a double tap | `modules/auth/test/src/presentation/email_verification/cubit/resend_countdown_cubit_test.dart` | |
| Widget | `modules/compose/test/presentation/common/discard_changes_dialog_test.dart` | The folder |
| Flow, nothing is sent | `test/flows/us01/composer_modal_flow_test.dart` | |
| Flow, a write | `test/flows/us21/topic_save_flow_test.dart` | The checks on widget fields |
| Robot | `test/support/robots/compose_robot.dart` | |
| Test of the harness | `test/support/net/fixture_backend_test.dart` | |
| On a device | `patrol_test/guest_vote_gate_test.dart` | The ending: it does not check unknown requests (AT-26) |

Reasons behind the setup are on the page `kien-truc-test-va-code` of the project wiki
(in Vietnamese).

## Additions per rule

| Rule | In StockBook |
|---|---|
| AT-07 | `flow.finish()` moves fake time by 6 seconds in total |
| AT-08 | There is no `flutter_test_config.dart`, so a missed tap only prints a warning. Read the test output for it, and report the missing setting once per review |
| AT-09 | When the case only says "as in Figma", a visual detail the test does not check is `should` |
| AT-11 | Start with the key from `cases.csv`: `FE-MB-F002-US24-014#1 X closes the form and sends nothing`. When the case is not in the file, ask; do not make up a key |
| AT-17 | The time parameter is usually called `now` |
| AT-19 | `RealNetworkGuard` refuses and records, but nothing fails the test yet. The check belongs in `FlowSession._tearDown` and `startJourney`, leaving out `JourneyHarness.connectivityProbeHosts`. Until it is there, report it once per review |
| AT-20 | Reason format: `<case_key>: <reason> [ticket: <ID or TBD>, hạn: YYYY-MM-DD]`, where `hạn` is the deadline. `TBD` is `should`. In flow tests use `testWidgetsSkip`; a module cannot import it, so wrap the test in a `group` there |
| AT-22 | Most robots are named after a story (`Us07...`). Extend them, and name a new one after its screen. Find existing keys with `grep -rn "'the-key'" test/support/robots test/flows` |
| AT-26 | `FlowSession` checks for unknown requests. A Patrol test calls `harness.backend.expectNoUnmatchedRequests()` at the end |
| AT-27 | Write the source and date in the notes of `ROUTES.md`, then run `python3 -sS tool/sbt_fixtures.py`. New user IDs are UUIDs: with another form, the profile route treats the ID as a username |
| AT-28 | `journey_harness.dart`, `flow_session.dart`, `scenario.dart`, `net/**`, `drivers/**` and `tool/sbt` change in their own MR |
| AT-29 | Fake email: `tester@stockbook.test` |

## Looser than the shared rules, and why

| Rule | In StockBook | Reason |
|---|---|---|
| AT-01 | A QE case uses the layer in `cases.csv`. If it looks wrong, one `nit` for the whole file | QE owns the layer; a change goes through their workbook |
| AT-20 | A flaky test may be skipped as "quarantine", within the limits in `qe-case-tests` | Team decision, with a ticket and a deadline |
| Review, step 1 | Ask the user before running the tests of someone else's MR | `stockbook-review` says read only; the team has not decided |

## Where other skills say something else

Follow the last column, and do not report existing tests that follow the other skill.

| Topic | Other skill | Follow |
|---|---|---|
| Flow test that only reads data | `qe-case-tests`: always check the request | AT-06 |
| `DateTime.now()` in a test | `qe-case-tests`: not allowed | AT-17, because much app code still calls it directly |
| Fixture in the wrong folder, or no row in `ROUTES.md` | `stockbook-review`: `high` | `should` (AT-27) |
| Widget tests | `flutter-testing`: only when asked | AT-02: write one when no other level proves the behavior |
| Cubit in a widget test | `flutter-testing`: mock it | New tests use the real cubit with a mocked repository |

## Commands

| To do | Command |
|---|---|
| Generate code in a temporary copy, after `flutter pub get` | `bash scripts/generate.sh` |
| One flow test | `flutter test --no-pub test/flows/<usxx>/<file>` |
| All flow tests | `bash tool/sbt flows` |
| Test of a module | `cd modules/<m> && flutter test --no-pub test/<file>` |
| On a device | `bash tool/sbt e2e ios` or `bash tool/sbt e2e android` |

For the scan in the shared skills, add
`--config "${CLAUDE_SKILL_DIR}/at_scan.json"`, and `--cases` with the
path of `cases.csv`. On a branch without that file, take it from `origin/test/report` with
`git show` and write it to a temporary folder.

## Severity in reports

When the target branch has `docs/ai-sdlc/review-checklist.md`, use its names: `block` is
`high`, except AT-02, AT-19 and AT-29, which are `blocker`; `should` is `medium`; `nit` is
`low`. Otherwise keep the shared names.

If this session wrote the tests, give the review to the `reviewer` subagent when the
branch has it.
