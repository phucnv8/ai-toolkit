---
name: flutter-test-conventions
description: Flutter test conventions (rules AT-01 to AT-31) for unit, widget, flow and on-device tests, robots, fakes and fixtures, plus the folder layout that says where each test belongs. Use when writing, editing or reviewing files under test/, testing/, integration_test/ or patrol_test/, or when asked where a test should go, whether it may call a real server, whether a simulator is enough, or when it should run.
---

# Flutter test conventions

A test earns its place when it goes red if the app breaks, stays green if the app is right, and gives the same answer on every run. The question to ask of every test: **if the behavior in its name were removed from the app, which `expect` would fail?**

Each rule has a level: `block` (fix before merging), `should` (fix, or write down why not), `nit` (optional). How to judge a rule, its exceptions and examples are in [references/rules.md](references/rules.md); read the entry before reporting a violation.

Where a test file goes, and what stays real or is faked for each part of the app: [references/architecture.md](references/architecture.md).

Real server or fake, simulator or phone, what to run when, flaky tests, coverage: [references/strategy.md](references/strategy.md).

If the project has its own test skill that extends these rules, read that too. It may add or tighten rules and gives the real names of the project's harness. See [references/project-layer.md](references/project-layer.md) to create one.

## Test the right thing
- **AT-01** `should` Use the lowest level that proves the behavior.
- **AT-02** `block` New behavior has tests for success and for failure.
- **AT-03** `block` A bug fix comes with a test that reproduces the bug.

## Catch real defects
- **AT-04** `block` Check at least one observable result, one that fails when the behavior is gone.
- **AT-05** `should` Check results, not how the code works inside.
- **AT-06** `should` For writes, check the content sent, the number of sends and the screen.
- **AT-07** `should` Check "nothing happened" only after a definite point in time.
- **AT-08** `block` Never let a tap miss while the test stays green.
- **AT-09** `should` Write expected values literally, taken from the requirement.

## Readable by someone else
- **AT-10** `should` One test, one behavior, three parts: arrange, act, assert.
- **AT-11** `should` The name states the action and the result.
- **AT-12** `should` Data that decides the result is visible in the test body.
- **AT-13** `should` No `if`, loops of actions or calculations in the test body.
- **AT-14** `nit` The failure message says what went wrong.

## Same answer every run
- **AT-15** `block` No fixed waits in real time.
- **AT-16** `should` Wait for the condition, do not guess the number of frames.
- **AT-17** `should` Do not depend on the real clock or on random values.
- **AT-18** `block` Tests are independent and restore whatever they share.
- **AT-19** `block` No real network.
- **AT-20** `block` No retries, longer timeouts or skips to hide a failure.

## Organized test code
- **AT-21** `should` Tests call robots; robots drive the UI.
- **AT-22** `should` One robot per screen, each finder declared once.
- **AT-23** `should` Find elements by key or label first, then text, then type.
- **AT-24** `nit` Robots hold no business assertions.

## Fakes and fixtures
- **AT-25** `should` Fake only the edges of the app.
- **AT-26** `block` Fakes fail on requests they do not know.
- **AT-27** `should` Fixtures match the API contract and name their source.
- **AT-28** `block` Shared test code has its own tests.
- **AT-29** `block` No secrets and no real people's data.

## Devices and refactors
- **AT-30** `should` On-device tests only for what needs a device.
- **AT-31** `should` A refactor does not change expected results.

## Which rules apply to which file

| File | Usual place | Rules |
|---|---|---|
| Unit test, state test | `test/**_test.dart` | 01-05, 07, 09-15, 17-20, 25, 29, 31 |
| Widget test | same, uses `testWidgets` | as above, plus 08, 16, 23 |
| Flow test | `test/flows/` | 01-26, 29, 31; add 27 when the test builds server responses itself |
| On-device test | `integration_test/`, `patrol_test/` | as flow test, plus 30 |
| Robot | `robots/`, `*_robot.dart` | 08, 13, 15, 16, 21-24, 29; add 28 when it calculates something |
| Harness, fakes, helpers | `testing/`, other files in test folders | 14, 15, 17-19, 26-29 |
| Fixture | `fixtures/**` | 17, 27, 29 |

Never change app code only to make a test pass. When the app differs from the requirement, keep the test true to the requirement, skip it as AT-20 describes and report the difference.

Where the rules come from, and where the sources disagree: [references/sources.md](references/sources.md).
