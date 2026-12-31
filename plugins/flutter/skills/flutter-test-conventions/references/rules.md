# How to judge the 31 rules

The marks after each title show how well the rule is supported: ●●● two or more independent sources, ●● one source, ● inference or experience. Sources are in [sources.md](sources.md).

| Term | Meaning |
|---|---|
| Flow test | Runs several real screens of the app on the Dart VM against a fake server |
| On-device test | Runs on a phone, simulator or emulator: `integration_test`, Patrol |
| Robot | A class that groups the actions of one screen (page object) |
| Driver | The layer that taps, types and waits. Without one, robots use `WidgetTester` directly |
| Harness | Shared code that boots the app, the fake server and the driver |
| Wait helper | A function that pumps until a condition holds and fails on timeout |
| State class | Cubit, Bloc, Notifier or ViewModel |
| Case ID | The ID of a test case managed by QA, when the project keeps such a list |

## 1. Test the right thing

**AT-01 · `should` · Use the lowest level that proves the behavior ●●●**
- Small tests run fast and point straight at the defect.
- Judge: if the behavior can still be proven without the other screens, move the test down to a widget or unit test. Flow tests are for behavior that needs several modules working together.

**AT-02 · `block` · New behavior has tests for success and for failure ●●●**
- Judge: list the failure paths the change adds or alters (offline, 4xx/5xx, empty data). Each has a test at some level. A skipped test does not count.
- A change to the tables of a database on the phone alters behavior for everyone who updates the app. It needs an upgrade test from the released versions, one that also checks that the data is still there. Template: section 2 of [special-tests.md](../../write-flutter-tests/references/special-tests.md).
- A change that only adds tests for existing code is not blocked by this rule.

**AT-03 · `block` · A bug fix comes with a test that reproduces the bug ●●●**
- Judge: with the fix removed, the new test must fail, and the description says this was tried.

## 2. Catch real defects

**AT-04 · `block` · Check at least one observable result ●●**
- **If the behavior in the test's name were removed, would the test fail?** Still green means a violation.
- Valid results: what the user sees, what the server receives, a value or state exposed to callers. A wait helper with a timeout counts, because it fails when time runs out. Walking through screens without checking a result does not.
- Common miss: the name says "debounces for 300 ms" but the test only waits longer than 300 ms and checks the result. It must also check just before 300 ms.

**AT-05 · `should` · Check results, not how the code works inside ●●●**
- Violations: `verify` on a read-only call when the state already proves it; reading source code to count widgets; reading private widget fields; `findsNothing` on a widget type when the point is that some text is not shown.
- Not violations: checking the sequence of states a state class emits; checking a request that writes data; counting calls when the number of calls is the requirement.

**AT-06 · `should` · For writes, check content, count and screen ●**
- Applies when the test is about sending something: post, edit, delete, like, order.
- Three checks: the right content was sent, it was sent the right number of times, and the user sees the right thing afterwards.
- When the test only reads data, the right result on screen is enough. Check the request as well when the screen would look the same with a wrong parameter, such as a filter or a page number (AT-26).

  ```dart
  expect(requests.last.body, {'id': 'item-1'});
  await closeApp(tester);            // let pending work finish
  expect(requests, hasLength(1));    // sent exactly once
  ```

**AT-07 · `should` · Check "nothing happened" only after a definite point ●**
- A check that runs too early is always green, because the app has not had time to go wrong. Two things are needed.
- First, a definite point before the check:

  | What is checked | Point |
  |---|---|
  | No request is sent | Close the app, then check the exact method and path |
  | No screen or message appears | Wait for a sign that the action was handled; without one, `pump` past the longest delay and state the number |
  | Still on the same screen | `pump` 1 second so the page transition ends; right away, a closing screen is still in the tree |
  | A state class does nothing | Move fake time past the timers of that class |

- Second, the finder used with `findsNothing` must match that element somewhere else in the suite. With a mistyped key, `findsNothing` always holds.
- **Closing the app** (`closeApp` in AT-06) means: `pump` enough fake time for every timer to fire (longer than the longest timer still running), then `pumpWidget(const SizedBox())`. Make it one shared helper.
- Check the screen before closing the app. Afterwards `findsNothing` always holds.

**AT-08 · `block` · Never let a tap miss while the test stays green ●●**
- When a button is covered, Flutter only prints a warning and carries on. Set `WidgetController.hitTestWarningShouldBeFatal = true` once in `flutter_test_config.dart` and a missed tap fails the test.
- `warnIfMissed: false` only when the target is meant not to react, with a comment above it saying why.
- `tapAt(offset)` only when the position is what is being tested: tapping outside to dismiss, a second tap where the button has just disappeared.

**AT-09 · `should` · Write expected values literally, from the requirement ●●**
- Wrong: `expect(text, formatPrice(12500))`. Right: `expect(text, '12,500')`.
- Raise to `block` when the expected value comes from the app itself: an app function calculates it, or the app was run and its output copied into `expect`. When the app is wrong, such a test stays green.
- An unusual value must be traceable to the spec, the test case or the design.
- Strings from the app's translations are fine for finding an element. Wording that appears in the test name or in the expected result of a case is a requirement: write it out.
- **A test that carries a case ID must match that case:** every step, the right data, the right result. A missing step, changed data, or the app's current wording copied without a note raises this to `block`, because the report will mark an unchecked case as passed. Visual details (size, corner radius) stay `should`: check them, or note that a golden test covers them.

## 3. Readable by someone else

**AT-10 · `should` · One test, one behavior, three parts ●●**
- Arrange, act, assert. Split the test if a failure does not say which behavior broke. A long journey may have several act-assert pairs when they serve one purpose.

**AT-11 · `should` · The name states the action and the result ●●●**
- Good: `tapping X closes the form and sends nothing`. Not enough: `test form`.
- When the project keeps a list of test cases, the name starts with an existing case ID.
- All names in one file use the same language.

**AT-12 · `should` · Deciding data is visible in the test body ●●**
- For each `expect`, the input that produces it is in the test body or is a named argument of a helper. Repeating a few lines across tests is fine.
- Data from a fixture: add one line saying which value in the fixture decides the result.

**AT-13 · `should` · No `if`, loops of actions or calculations in the test body ●●●**
- Allowed: an outer loop that generates tests from a table; a loop that repeats one check with a `reason`; `for` inside a list literal.
- Not allowed: `if (button found) tap`; a loop holding different actions. Repeating a single action (deleting 3 characters, ticking 9 boxes) is a `nit`, unless the name is about one particular repetition: then also check just before it.
- Helpers and robots may use `if` when every branch leads to the same state and the helper waits for that state before returning.

**AT-14 · `nit` · The failure message says what went wrong ●●●**
- `expect` on a boolean or a bare number has a `reason`; a wait helper describes what it waits for. In a short unit test the name is enough.
- Raise to `should` for changes to the harness.

## 4. Same answer every run

**AT-15 · `block` · No fixed waits in real time ●●●**
- Violations: `sleep`, a non-zero `Future.delayed`, or `Timer(` used to wait for the app.
- Inside `testWidgets` time is fake and does not move by itself, so awaiting a non-zero `Future.delayed` outside `tester.runAsync` never finishes: the test hangs until its timeout.
- Allowed: `tester.pump(Duration(...))`, which moves fake time; the very short pause inside a wait helper that has a timeout.
- Lower to `should`: `blocTest(wait: ...)`. It is a real wait but a stable one; prefer `fakeAsync` or passing the delay through the constructor.

**AT-16 · `should` · Wait for the condition, do not guess frames ●●●**
- After an action that starts asynchronous work, the next line waits for the result of that work: the element appears, the request is sent. A few `pump()` calls do not replace this.
- `pumpAndSettle` fails when the screen has an endless animation.
- A wait helper given `finder.first` or `.last` cannot wait: with no match, Flutter throws "Bad state: No element" at once. Wait for the plain finder, then take `.last`.

**AT-17 · `should` · No dependence on the real clock or random values ●●●**
- Ask: would it pass at 23:59, at the weekend, next year? If not, raise to `block`.
- Would it pass in another time zone? Write instants with `DateTime.utc`; a `DateTime(...)` or `toLocal()` follows the machine, and CI usually runs in UTC. When a test is red in one zone only, look at the app first: a rule about a business day must not follow the time zone of the phone.
- Expiry dates in fixtures are far enough away and commented, or computed at run time.
- Code that takes a clock or a `now` parameter: pass a fixed time. App that reads the time through `package:clock`: set it with `withClock` or count from `clock.now()`, and do not use `DateTime.now()` in the test.
- App that calls `DateTime.now()` directly: call it once in the test, store it, and compute the data from it, a few seconds away from the point where the result changes (5 minutes 10 seconds ago, not 5 minutes). `tester.pump` does not move this clock, and with a fixed date "5 minutes ago" becomes "1 year ago".

**AT-18 · `block` · Independent tests that restore what they share ●●●**
- No global variable that one test writes and another reads.
- Each test starts empty and creates or seeds what it needs, in `setUp` or in its body. Mutable data created in `setUpAll` is shared: a test that deletes a row breaks the next one.
- Whoever changes a plugin's `platform` instance, `HttpOverrides`, the screen size or temporary files restores them with `addTearDown` right next to the change. Cleaning up at the end of the body is not enough, because a failing test never gets there.
- On-device tests may skip the cleanup when the run command gives each test a fresh process.
- Exception: dispose `tester.ensureSemantics()` at the end of the body, because Flutter checks it before `addTearDown` callbacks run.

**AT-19 · `block` · No real network ●●●**
- Every request goes to a fake server. Never switch the network guard off.
- Exception: a live test, one that needs the real server on purpose, such as comparing fixtures with the API or a few main journeys before a release. It has its own tag that the normal command skips, never blocks a merge, and follows the safety rules in [strategy.md](strategy.md). Without the tag it is a violation.
- Check that the list of refused connections is empty in **one** place: the shared test setup or the harness. Checked file by file, some file will forget it. When there is no such place, report it once, not for every file.

**AT-20 · `block` · No retries, longer timeouts or skips to hide a failure ●●●**
- No `retry`. A longer timeout needs a measured reason.
- A skipped test shows its reason when run, with a ticket or the name of the person who handles it; with neither, `should`. A bare `skip: true` is a violation. A project may also ask for a deadline.
- The `skip` of `testWidgets` only takes true or false; a string there keeps the whole file from compiling. The `skip` of `blocTest` is a number of states to leave out, not a reason. For both, wrap the test in a `group` with `skip: 'reason'` so the reason shows when run.
- A flaky test may be set aside (quarantine) only with a ticket, an owner and a deadline.
- A test skipped because the app is wrong must fail under `--run-skipped`, at the exact point where the app is wrong.

## 5. Organized test code

**AT-21 · `should` · Tests call robots; robots drive the UI ●●●**
- Applies to flow and on-device tests: the body does not call `tester.tap`, `enterText` or `drag` directly. Unit and widget tests may.
- Allowed: `expect(Robot.someFinder, findsOneWidget)`; a system action the driver does not support, used in a single test. When a second test needs it, move it to the driver or a robot.
- When there is a driver, a robot holds `WidgetTester` only for reading.
- No robots yet: create one when a second test goes through the same screen.

**AT-22 · `should` · One robot per screen, each finder declared once ●●●**
- Name it after the screen or UI block (`CartRobot`), not after a requirement (`Story12Robot`).
- Before adding a key, search the test folders for it and reuse the existing finder.

**AT-23 · `should` · Order of preference for finders ●●●**
1. A key named for its meaning, or an accessibility label.
2. Visible text, when the wording is what is being checked or there is no key yet.
3. `find.byType` of a public widget, when the screen has exactly one.
- Avoid: `runtimeType`; paths through several ancestors; `.first`, `.last` or `.at(n)` to pick any match when order is not the point.
- A scrolling list builds only what is near the viewport, so a finder cannot count items further away. Scroll to them, or check the count in the state class test.
- Missing key: request it in a separate app change. A test-only change does not edit app code.

**AT-24 · `nit` · Robots hold no business assertions ●●**
- A robot may wait for its own screen and return simple values. Checks on content, counts and requests belong in the test body.

## 6. Fakes and fixtures

**AT-25 · `should` · Fake only the edges of the app ●●●**
- Edges: network, device plugins, clock, device storage. A flow test does not replace repositories or state classes.
- Unit and widget tests may fake the layer directly below. Reuse a shared fake when there is one.

**AT-26 · `block` · Fakes fail on requests they do not know ●●●**
- A request that is not in the list must fail the test, at every level including on-device tests. Returning a 404 to the app is not enough, because the app may swallow it.
- When the requirement is about parameters, filters, paging or the body, the fake checks them or the test checks the recorded request.
- A mock that accepts `any()` and returns a default also hides unknown requests: `verify` the real arguments, above all when the expected result is "empty".

**AT-27 · `should` · Fixtures match the API contract and name their source ●●●**
- For a newly faked API, record the source (Swagger, Postman) and the date, in a comment on the fixture or in a file next to it. Without documentation, write "not confirmed with the backend".
- Field names and types are the real ones and parse with the real DTO. Raise to `block` when the structure differs from the API: a wrong field name or type, a missing required field, a missing or extra wrapper. The test then passes on data the app never receives.
- A missing source note or a fixture in the wrong folder stays `should`. Do not copy one JSON into several files.
- Keep the real **shape** of a value when the app branches on it. If the app picks a path by the format of an ID, a made-up ID in another format sends it down the wrong path.

**AT-28 · `block` · Shared test code has its own tests ●●●**
- Applies to the boot harness, wait helpers, driver, fake server, network guard, scripts, robots that calculate something and fakes with rules of their own (filtering, sorting, paging). Not to fakes that only store and return data, robots that only forward actions, or a fake server private to one group of tests that only returns fixtures.
- A change to the behavior of shared test code comes with a test, and the common test command runs that test.

**AT-29 · `block` · No secrets and no real people's data ●●**
- Applies to test code, fixtures, logs and screenshots. Use values that are clearly fake, such as `tester@example.com`.

## 7. Devices and refactors

**AT-30 · `should` · On-device tests only for what needs a device ●●●**
- Permission dialogs, the real photo library, notifications, opening the app from a link in another app, the system ending the app in the background. How the app **reacts** to a link, to a refused permission or to going to the background needs no device.
- The iOS simulator runs only debug builds, and an emulator shares the speed of the computer. Do not draw conclusions about speed or the release build from a debug run there; see [strategy.md](strategy.md). Do not repeat what a flow test already proves, except for a few tests of the most important journeys.

**AT-31 · `should` · A refactor does not change expected results ●●**
- Look at every `expect` that was edited or removed. Each has a reason: the behavior really changed (then it is not a refactor), or the old test was tied to internals (AT-05). Without a reason, raise to `block`.
