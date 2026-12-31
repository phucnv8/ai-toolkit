# Test strategy: real or fake, which device, when to run

[rules.md](rules.md) says what a good test looks like, [architecture.md](architecture.md)
where it goes. This file answers the questions around them. A line without a link is our own
judgment. A project may decide differently; its project skill then says so.

## 1. Real server or fake

| Test | Server | Runs | When it is red |
|---|---|---|---|
| Unit, widget, golden, flow | Fake | On every change | Blocks the merge |
| On a device, for the system UI | Fake | After the merge or every night | Fixed the same day |
| Comparison of fixtures with the API | **Real, test environment** | Every day | Someone gets the task; it does not block merges |
| A few main journeys on a device | **Real, test environment** | Every night, before a release | The release waits |
| Quick look after a release | **Production, reading only** | After the release | Alarm |

- Tests that block a merge never call a real server. A server of another team goes down for
  reasons that have nothing to do with the change ([Google](https://abseil.io/resources/swe-book/html/ch14.html), [Android](https://developer.android.com/training/testing/fundamentals/strategies)).
- Fakes drift away from the real thing, so something has to compare them with it, once a day is
  usually enough ([Fowler](https://martinfowler.com/bliki/ContractTest.html)).
- Rules that live on the server are tested at its API by whoever owns them, not through the
  screens of the app.

**Rules for a test that calls a real server** (a "live" test, the exception in AT-19):

1. It has its own tag, and the normal test command skips that tag. Template: section 3 of
   [special-tests.md](../../write-flutter-tests/references/special-tests.md).
2. It writes only in a test environment. On production it only reads.
3. It uses accounts made for testing ([Microsoft](https://microsoft.github.io/code-with-engineering-playbook/automated-testing/synthetic-monitoring-tests/)); tests that run at the same time each have their own ([Playwright](https://playwright.dev/docs/auth)).
4. It creates its own data with a unique ID. It does not rely on data that "should still be there".
5. It checks shape and rules, not concrete values.
6. Passwords and tokens come from the environment and never reach the log. Check that verbose
   request logging is off.
7. It signs in the simple way. The login page of a third party (Google, Apple) blocks robots.

Before the first live test, the project needs test accounts, a way to clean up and someone who
handles a red run. Check **every** address in the app's configuration: a development build may
still point one service at production. When any of this is missing, do not write live tests; report it.

## 2. Simulator or real phone

| To check | Simulator or emulator | Real phone |
|---|---|---|
| Logic, layout, navigation | Enough | A look before the release |
| Permission dialogs, photo library | Enough | A look before the release |
| Smooth scrolling, startup time | Tells nothing | **Needed** |
| The **release** build | iOS: cannot run it. Android: starts there, enough to see it crash | **Needed** |
| Wi-Fi to mobile data, weak signal | Partly | Better |
| Installing over the old version | Partly | Better |
| Defects of one phone brand | Do not appear | Needed for brands many people use |

- The iOS simulator runs only debug builds, and tests on an Android emulator normally use one too. Such a green run does not prove that the build people download works ([build modes](https://docs.flutter.dev/testing/build-modes)).
- Run on at least one real phone before a release ([Apple](https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices)).
- Choose phones by what the people using the app have, not by what lies in the drawer ([ISTQB](https://www.istqb.org/wp-content/uploads/2024/11/ISTQB-CT-MAT_Syllabus_v1.0_2019.pdf)). A good start: one iPhone and two Android phones, one of them slow.

## 3. When to run what

| Moment | What | Server | Device |
|---|---|---|---|
| Before the merge | Unit, widget, golden, flow | Fake | None |
| Every night | The above, tests on a simulator, comparison with the API | Fake and test environment | Simulator |
| Before a release | The above, the release build, installing over the old version, performance, security, accessibility, manual checks | Test environment | **Real phone** |
| After a release | Staged rollout, crash reports, a quick look | Production, reading only | The phones of the users |

- The earlier a test runs, the faster and steadier it must be ([Android](https://developer.android.com/training/testing/fundamentals/strategies)).
- A nightly run needs a person who reads the result. Otherwise it stays red for weeks.
- A version that is on people's phones cannot be taken back. That is why the step before the
  release is heavier than for a website, and why a staged rollout ([App Store](https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases), [Google Play](https://support.google.com/googleplay/android-developer/answer/6346149)) is worth it.

## 4. Regression and smoke

- **Regression:** running existing tests again after a change. First the package that changed and
  the flows through it, then everything. Every fixed bug adds one test (AT-03).
- **Smoke:** a handful of tests that answer "is this build worth testing at all?". Choose them
  with the question "would we release if this were broken?". Tag them; when every test has the
  tag, it means nothing.

## 5. Flaky tests

A flaky test is green and red on the same code. It teaches people to ignore red.

1. Take it out of the runs that block a merge at once (quarantine), with a ticket, an owner and a
   deadline. Limit how many there may be or how long ([Fowler](https://martinfowler.com/articles/nonDeterminism.html) mentions eight tests, or a week).
2. Do not rerun until it is green (AT-20).
3. Find the cause:

| Cause | Fix |
|---|---|
| Tests share data | Create everything in `setUp` (AT-18) |
| Waits a fixed time | Wait for the condition (AT-15, AT-16) |
| Calls a real server | Fake server (AT-19) |
| Reads the clock or the time zone | Pass the time in (AT-17) |
| Something stays open | Close it in `tearDown`: state class, database, stream |

## 6. Coverage

Coverage says a line was run, not that anything checked it.

- Use it to find code without tests, not as a grade. A target gets met with poor tests ([Fowler](https://martinfowler.com/bliki/TestCoverage.html)).
- Count small tests only. A flow test runs through many lines without checking them ([Google](https://abseil.io/resources/swe-book/html/ch11.html)).
- Look at the lines of the change, not at the number for the whole repository.
- To know whether a line is really checked, break it: [break-the-app.md](break-the-app.md).

## 7. Which machine

| Work | Linux | Linux with an Android phone | Mac |
|---|---|---|---|
| Format, analyze, unit, widget, flow | Yes | | |
| Database tests | Yes, with SQLite installed (`libsqlite3-dev` on Debian and Ubuntu) | | |
| Goldens | Yes, when the images were made on Linux too | | |
| Comparison with the API | Yes, when it can reach the server | | |
| Android on a device | Emulator needs [KVM](https://developer.android.com/studio/run/emulator-acceleration) | Yes | |
| Android performance | | Yes | |
| Android release build | On an emulator, only to see that it starts | Yes | |
| Anything on iOS | | | Needed, for [Xcode](https://docs.flutter.dev/deployment/ios) |

- Without a CI machine, start with the first line. It holds most tests and needs no device.
- CI usually runs in UTC. A test that depends on the time zone goes red there first.
- One phone runs one job at a time; let the others queue.
- Without a Mac on CI, someone runs the iOS tests by hand before a release. A green CI says
  nothing about iOS.

## 8. When the project cannot follow this

Write the exception down in the project skill, so that nobody reports it again and nobody forgets
it: what is not done, why, what can go wrong, what is done instead, and when to look at it again.
Performance, comparison with the real API and security scans are common examples early in a project.
