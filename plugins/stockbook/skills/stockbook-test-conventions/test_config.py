"""Check at_scan.json against the scan script of the review-flutter-tests skill.

Run: python3 -sS <this folder>/test_config.py
"""
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = "review-flutter-tests/scripts"
# Next to this skill in a project, or in the flutter plugin of a marketplace.
sys.path[:0] = [str(HERE.parent / SCRIPTS), str(HERE.parents[2] / "flutter/skills" / SCRIPTS)]
from at_scan import Config, case_ids, classify, scan  # noqa: E402

CONFIG = Config.load(str(HERE / "at_scan.json"))


class StockBookConfigTest(unittest.TestCase):
    def test_kinds(self):
        cases = {
            "test/flows/us07/a_flow_test.dart": "flow",
            "patrol_test/a_test.dart": "device",
            "test/support/robots/feed_robot.dart": "robot",
            "test/support/net/backend_test.dart": "unit",
            "test/fixtures/http/post/a.json": "fixture",
            "modules/post/test/qe/a_test.dart": "unit",
            "tool/tc.py": "support",
            "tool/sbt": "support",
            "tool/naming_check.py": None,
            "test/support/fixture_catalog.dart": None,
            "modules/post/lib/src/a.dart": None,
        }
        for path, kind in cases.items():
            with self.subTest(path):
                self.assertEqual(classify(path, config=CONFIG), kind)

    def test_case_key(self):
        line = "  testWidgets('FE-MB-F002-US07-137#3 a reply quotes', (t) async {"
        self.assertEqual(case_ids([(3, line)], CONFIG.case_id), [(3, "FE-MB-F002-US07-137#3")])

    def test_vn_email_domains(self):
        found = lambda text: [hit[0] for hit in scan("fixture", [(1, text)], CONFIG)]  # noqa: E731
        self.assertEqual(found('"email": "jane.doe@mail.company.com.vn"'), ["AT-29"])
        self.assertEqual(found('"email": "jane.doe@company.vn"'), ["AT-29"])
        self.assertEqual(found('"email": "tester@stockbook.test"'), [])


if __name__ == "__main__":
    unittest.main()
