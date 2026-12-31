# Add a project layer

The rules here name no project, folder or helper. When a project has its own harness, folders or case IDs, put those in a separate project skill, not in these ones.

## 1. Create the project skill

The project can use the shared skills in two ways: install the `flutter` plugin, or copy the three skill folders into `.claude/skills/` when the whole team must have them without a plugin. Copy them unchanged, so that `diff -r` shows when a copy is behind.

Create `.claude/skills/<project>-test-conventions/SKILL.md` in the project. Start it with "Read `flutter-test-conventions` first; this file only adds what is specific to this project." Then answer the questions that apply:

| Question | Rules |
|---|---|
| What boots the app in a flow test? Which helper closes it? | 06, 07 |
| What are the wait helpers called? Is there one for requests? | 04, 16 |
| Where is the fake server? What fails the test on an unknown request? | 26 |
| What blocks the real network, and does it fail the test by itself? | 19 |
| Where are robots, the driver and fixtures? | 21, 22, 27 |
| What does a case ID look like? Where is the list of test cases? | 09, 11 |
| How is a test skipped here? | 20 |
| Which severity names does the team use? | all |
| Which kinds of test has the project decided not to do yet, and why? | [strategy.md](strategy.md) section 8 |
| May a test call a real server? Which accounts and addresses? | 19 |
| Which commands run the tests and the code generation? | review |
| Which work belongs to other skills of the project? | all |

**What belongs in the project skill.** Ask of every sentence: would it also be true in another Flutter project? If yes, it belongs in the shared rules, so propose the change there. If no, because it names a class, folder, command, ID format or a decision of this team, it belongs here.

Refer to a rule by its ID and do not renumber. A project may add or tighten rules; loosening one needs a written reason. Do not repeat the shared rules in the project skill.

## 2. Configure the scan script, when folders differ

`at_scan.py` in the `review-flutter-tests` skill works without configuration for the folders listed in [SKILL.md](../SKILL.md). Otherwise add a JSON file to the project skill and pass it with `--config`. Every entry is optional:

```json
{
  "kinds": [
    ["flow", "^test/journeys/.*_test\\.dart$"],
    [null, "generated_catalog\\.dart$"]
  ],
  "patterns": [
    ["AT-29", "@corp\\.example\\b", ["unit", "widget", "flow", "fixture"], "real person's data?"]
  ],
  "case_id": "TC-[0-9]+",
  "case_id_column": "id",
  "case_columns": ["steps", "expected"]
}
```

| Entry | Meaning |
|---|---|
| `kinds` | Pairs of [kind, path pattern], tried before the defaults; the first match wins. `null` ignores the file |
| `patterns` | Extra lines to look for: [rule, pattern, kinds, note] |
| `case_id` | Pattern of the case ID at the start of a test name. Needed for `--cases` |
| `case_id_column` | Column of the CSV file that holds the case ID |
| `case_columns` | Columns to print for comparison |

Kinds: `unit`, `widget`, `flow`, `device`, `robot`, `support`, `fixture`.

## 3. Load the skills when a test file is opened, if wanted

A plugin cannot ship files for `.claude/rules/`, so add one to the project yourself. Keep it to a pointer and the few project points that are easy to miss:

```markdown
---
paths:
  - "test/**"
  - "integration_test/**"
---

Before writing, editing or reviewing a test, load the skills
`flutter-test-conventions` and `<project>-test-conventions`.
```

## 4. Check the setup

- Run the script on an old change and look for files with the wrong kind.
- Judge one test known to be good and one known to be weak.
