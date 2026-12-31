# ai-toolkit

A Claude Code plugin marketplace holding my personal rules and skills. One repo, several small plugins; each project installs only what it needs.

## Plugins

| Plugin | Contents | Depends on |
|---|---|---|
| `frontend` | Framework-agnostic web UI conventions, UI review | none |
| `react` | React conventions, component scaffolding | `frontend` |
| `nextjs` | Next.js App Router conventions, route scaffolding | `react`, `frontend` |
| `ts-core` | TypeScript conventions, type-error fixing | none |
| `dart` | Dart conventions, testing | none |
| `flutter` | Flutter conventions, feature scaffolding, test rules, test writing and review | `dart` |
| `stockbook` | One project only: StockBook test names, folders, case IDs and commands | `flutter`, `dart` |

`ts-core` is deliberately separate: install it next to `frontend`/`react`/`nextjs` for TypeScript projects, or alone for Node and libraries.

Dependencies are declared in each plugin's `plugin.json`. Installing a plugin also installs what it depends on, at the same scope.

**Dependencies are not resolved transitively** (verified by testing: installing `nextjs` with only `["react"]` installed `react` but left `frontend` missing, and both failed to load). So every plugin lists its *full* chain: `nextjs` declares `["react", "frontend"]`. When adding a plugin that sits on top of others, list all of them.

## Use in a project

Pick the stack you need:

```bash
# Next.js project
claude plugin marketplace add <your-github-user>/<this-repo> --scope project
claude plugin install nextjs@ai-toolkit --scope project
claude plugin install ts-core@ai-toolkit --scope project

# Flutter project
claude plugin marketplace add <your-github-user>/<this-repo> --scope project
claude plugin install flutter@ai-toolkit --scope project
```

To pre-register everything for the project (and for other machines), copy the matching file from `templates/project-settings/` to the project's `.claude/settings.json`. Every dependency is listed explicitly there so the result does not rely on dependency auto-enable behavior. Registration only takes effect after the workspace trust prompt is accepted.

Private repo: Claude Code uses your existing git credentials (`gh auth login && gh auth setup-git`).

## Skills are namespaced

Skills are invoked as `/<plugin>:<skill>`, for example `/nextjs:create-nextjs-route`, `/flutter:scaffold-flutter-feature`. Convention skills (`*-conventions`) are loaded automatically by Claude when their description matches the task.

## Updating

Plugins have no `version` field, so every commit is a new version. In a project:

```bash
claude plugin marketplace update ai-toolkit
claude plugin update nextjs@ai-toolkit
```

Once the repo stabilizes, add `version` to a plugin's `plugin.json` and bump it on each release (do not declare it in two places). To pin a project to a tag: `claude plugin marketplace add <user>/<repo>#v1.0.0`.

## Rules: what plugins cannot do

Plugins do not load a `CLAUDE.md` or `.claude/rules/` files. Rules are therefore written as `*-conventions` skills. Anything that must hold on every edit (formatting, lint) should be a hook or a project lint config rather than text. Keep a few always-on lines (build/test commands, architecture) in each project's own `CLAUDE.md`.

Path-scoped rule files are kept in `templates/project-rules/`; copy the one you need into the project's `.claude/rules/`.

## Adding a skill

1. Create `plugins/<plugin>/skills/<skill-name>/SKILL.md` with `name` and a `description` that says what it does and when to use it (put the key use case first).
2. Put it in the lowest plugin where it is true for every dependent (for example, a React-only rule goes in `react`, not `nextjs`).
3. Run `bash scripts/validate.sh`.

Do not copy a skill into several plugins; place it in a shared lower layer instead.

What is true for one project only goes in a plugin named after that project, such as `stockbook`, never in a shared plugin.

## Local testing

```bash
bash scripts/validate.sh
claude plugin marketplace add ./          # "." alone is rejected; use "./"
claude plugin install nextjs@ai-toolkit --scope local   # should report "+ 2 dependencies: react, frontend"
claude plugin list
claude plugin marketplace remove ai-toolkit   # clean up
```
