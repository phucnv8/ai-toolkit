# Sources of the test rules

Pages read between 2026-12-28 and 2026-12-31. Rules marked ● in [rules.md](rules.md) are inference or experience, not a statement of a source.

| Source | Rules |
|---|---|
| Google, *Software Engineering at Google*: [ch11](https://abseil.io/resources/swe-book/html/ch11.html), [ch12](https://abseil.io/resources/swe-book/html/ch12.html), [ch13](https://abseil.io/resources/swe-book/html/ch13.html), [ch14](https://abseil.io/resources/swe-book/html/ch14.html) | 01-03, 05, 06, 09-15, 18-20, 25-28, 30, 31 |
| ISTQB [Test Automation Engineering v2.0](https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTAL-TAE_Syllabus_v2.0.pdf), [Foundation Level v4.0](https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/) | 01, 04, 07, 11, 13, 14, 17, 21, 22, 27-29 |
| Martin Fowler: [Non-determinism](https://martinfowler.com/articles/nonDeterminism.html), [Page Object](https://martinfowler.com/bliki/PageObject.html), [Contract Test](https://martinfowler.com/bliki/ContractTest.html) | 15-22, 24, 27 |
| Flutter: [Testing overview](https://docs.flutter.dev/testing/overview), [tap](https://api.flutter.dev/flutter/flutter_test/WidgetController/tap.html), [pumpAndSettle](https://api.flutter.dev/flutter/flutter_test/WidgetTester/pumpAndSettle.html) | 01, 08, 16, 30 |
| Flutter: [flutter_test_config.dart](https://api.flutter.dev/flutter/flutter_test/), [hitTestWarningShouldBeFatal](https://api.flutter.dev/flutter/flutter_test/WidgetController/hitTestWarningShouldBeFatal.html) | 08, 19 |
| Android: [What to test](https://developer.android.com/training/testing/fundamentals/what-to-test), [Big test stability](https://developer.android.com/training/testing/instrumented-tests/stability) | 01, 02, 15, 16, 30 |
| [Effective Patrol](https://patrol.leancode.co/effective-patrol) | 11, 13, 22, 23 |
| [Playwright best practices](https://playwright.dev/docs/best-practices) | 05, 16, 18, 19, 23 |
| [DORA test automation](https://dora.dev/capabilities/test-automation/) | 03, 20 |
| Flutter: [accessibility](https://docs.flutter.dev/ui/accessibility/accessibility-testing), [measuring performance](https://docs.flutter.dev/perf/ui-performance), [profiling with an integration test](https://docs.flutter.dev/cookbook/testing/integration/profiling), [plugins in tests](https://docs.flutter.dev/testing/plugins-in-tests), [build modes](https://docs.flutter.dev/testing/build-modes) | 25, 30, special tests |
| Drift: [testing](https://drift.simonbinder.eu/testing/), [migration tests](https://drift.simonbinder.eu/migrations/tests/); Android: [migrating a Room database](https://developer.android.com/training/data-storage/room/migrating-db-versions) | 02, 18, special tests |
| ISTQB [Mobile Application Testing](https://www.istqb.org/wp-content/uploads/2024/11/ISTQB-CT-MAT_Syllabus_v1.0_2019.pdf), [OWASP MASVS](https://mas.owasp.org/MASVS/) | Special tests, strategy |
| [Betterment, fake HTTP in Flutter](https://www.betterment.com/engineering/end-to-end-ish-tests-using-fake-http-in-flutter) | 21, 25, 26 |

## Where the sources disagree

| Question | Positions | Choice here |
|---|---|---|
| Find by key or by text | Patrol: key. Playwright: what the user sees | Key first, because wording changes often |
| `expect` inside a robot | Fowler: better not, and says it is debated | Avoid, level `nit` |
| Rerunning a failed test | Android: acceptable for big tests, still fix them. Google: it only delays finding the cause | Not allowed |
| Hand-written fakes or mocks | Google, Android, Flutter: fakes. VGV, Bloc: mocks | Fakes first. A project that uses mocks consistently keeps them |
| A screen with its real state class or a mocked one | Flutter: real. VGV: mocked | Real |
| Ratio of test sizes | Google: about 80/15/5, called very rough. Fowler: do not be rigid | No number |

The basis for the folder layout is at the end of [architecture.md](architecture.md); [strategy.md](strategy.md) links its sources in the text.
