"""Run: python3 -m unittest discover -s plugins/flutter/skills/review-flutter-tests/scripts"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from at_scan import RULES, Config, added_lines, case_ids, classify, main, scan  # noqa: E402


def rules(kind, line):
    return [hit[0] for hit in scan(kind, [(1, line)])]


class ClassifyTest(unittest.TestCase):
    def test_kinds(self):
        cases = {
            "test/flows/cart/a_flow_test.dart": "flow",
            "test/cart_test.dart": "unit",
            "packages/cart/test/src/a_test.dart": "unit",
            "integration_test/a_test.dart": "device",
            "patrol_test/a_test.dart": "device",
            "patrol_test/start.dart": "support",
            "test/robots/cart_robot.dart": "robot",
            "integration_test/cart_robot.dart": "robot",
            "test/robots/cart_robot_test.dart": "unit",
            "test/helpers/pump_app.dart": "support",
            "test/fixtures/cart/a.json": "fixture",
            "testing/app.dart": "support",
            "testing/robots/cart_robot.dart": "robot",
            "testing/fixtures/cart.dart": "fixture",
            "test/fixtures/cart_test.dart": "unit",
            "test/testing/fake_server_test.dart": "unit",
            "test/mocks.mocks.dart": None,
            "test/goldens/a.png": None,
            "lib/src/a.dart": None,
            "docs/a.json": None,
        }
        for path, kind in cases.items():
            with self.subTest(path):
                self.assertEqual(classify(path), kind)

    def test_widget_test_is_told_apart_by_content(self):
        self.assertEqual(classify("test/a_test.dart", "testWidgets('x'"), "widget")
        self.assertEqual(classify("test/flows/a_test.dart", "testWidgets('x'"), "flow")

    def test_every_kind_has_rules(self):
        self.assertEqual(set(RULES), {"unit", "widget", "flow", "device", "robot", "support", "fixture"})


class ScanTest(unittest.TestCase):
    def test_flags(self):
        cases = [
            ("flow", "await tester.tap(x, warnIfMissed: false);", ["AT-08", "AT-21"]),
            ("unit", "await Future<void>.delayed(const Duration(seconds: 1));", ["AT-15"]),
            ("unit", "wait: const Duration(milliseconds: 350),", ["AT-15"]),
            ("flow", "skip: true,", ["AT-20"]),
            ("flow", "expect(find.byKey(k), findsNothing);", ["AT-07"]),
            ("unit", "expect: () => const <SearchState>[],", ["AT-07"]),
            ("support", "FilePicker.platform = Fake();", ["AT-18"]),
            ("robot", "expect(x, 1);", ["AT-24"]),
            ("fixture", '"expiryDate": "2026-12-31",', ["AT-17"]),
            ("fixture", '"email": "jane.doe@gmail.com"', ["AT-29"]),
            ("fixture", '"email": "jane.doe@mail.corp.com"', ["AT-29"]),
        ]
        for kind, line, expected in cases:
            with self.subTest(line):
                self.assertEqual(rules(kind, line), expected)

    def test_stays_quiet(self):
        cases = [
            ("unit", "await Future<void>.delayed(Duration.zero);"),
            ("unit", "// warnIfMissed: false would hide it"),
            ("unit", "if (a.instance == b) {"),
            ("unit", "skip: 2,"),
            ("widget", "await tester.tap(x);"),
            ("fixture", '"email": "tester@example.com"'),
            ("fixture", '"email": "tester@mail.example.com"'),
        ]
        for kind, line in cases:
            with self.subTest(line):
                self.assertEqual(rules(kind, line), [])


class CaseIdTest(unittest.TestCase):
    def test_reads_every_leading_id_once(self):
        lines = [
            (3, "  testWidgets('CART-7 removing an item empties the cart', (t) async {"),
            (9, "    'CART-1 CART-2 two cases',"),
            (12, "  skip: 'CART-7: the app keeps the item, see SHOP-12',"),
            (15, "  test('plain name for CART-9', () {});"),
        ]
        self.assertEqual(case_ids(lines, r"CART-\d+"), [(3, "CART-7"), (9, "CART-1"), (9, "CART-2")])


class ConfigTest(unittest.TestCase):
    def load(self, data):
        with tempfile.NamedTemporaryFile("w", suffix=".json") as file:
            json.dump(data, file)
            file.flush()
            return Config.load(file.name)

    def test_project_paths_win_over_the_defaults(self):
        config = self.load({"kinds": [["flow", "^test/story/"], [None, "catalog\\.dart$"]]})
        self.assertEqual(classify("test/story/a_test.dart", config=config), "flow")
        self.assertIsNone(classify("test/catalog.dart", config=config))
        self.assertEqual(classify("test/a_test.dart", config=config), "unit")

    def test_project_patterns_are_added(self):
        config = self.load({"patterns": [["AT-29", "@corp\\.test", ["fixture"], "real person?"]]})
        self.assertEqual([hit[0] for hit in scan("fixture", [(1, "a@corp.test")], config)], ["AT-29"])
        self.assertEqual(scan("unit", [(1, "a@corp.test")], config), [])

    def test_a_typo_is_refused(self):
        for data in ({"kind": []}, {"kinds": [["flows", "x"]]}, {"patterns": [["AT-01", "x", ["patrol"], ""]]}):
            with self.subTest(data), self.assertRaises(SystemExit):
                self.load(data)


class DiffTest(unittest.TestCase):
    def test_added_lines_keep_their_numbers(self):
        diff = "\n".join([
            "diff --git a/a_test.dart b/a_test.dart",
            "--- a/a_test.dart",
            "+++ b/a_test.dart",
            "@@ -3,2 +3,2 @@ void main() {",
            "-old",
            "-old 2",
            "+new 3",
            "+++ b/not_a_header",
            "@@ -10,0 +11 @@",
            "+new 11",
            "diff --git a/gone.dart b/gone.dart",
            "--- a/gone.dart",
            "+++ /dev/null",
            "@@ -1 +0,0 @@",
            "-gone",
        ])
        self.assertEqual(
            added_lines(diff),
            {"a_test.dart": [(3, "new 3"), (4, "++ b/not_a_header"), (11, "new 11")]},
        )


class OutputTest(unittest.TestCase):
    def test_a_fixture_without_hits_is_still_listed(self):
        with tempfile.TemporaryDirectory() as folder:
            fixture = Path(folder, "testing/fixtures/cart.dart")
            fixture.parent.mkdir(parents=True)
            fixture.write_text("const cart = '{}';\n", encoding="utf-8")
            with mock.patch("sys.argv", ["at_scan.py", "--paths", folder]):
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    main()
        self.assertIn("testing/fixtures/cart.dart", out.getvalue())


if __name__ == "__main__":
    unittest.main()
