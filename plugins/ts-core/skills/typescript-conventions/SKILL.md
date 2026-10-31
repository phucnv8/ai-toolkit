---
name: typescript-conventions
description: TypeScript conventions for strict typing, naming, error handling and module structure. Use when writing or editing .ts or .tsx files, defining types, or fixing type errors.
---

# TypeScript conventions

## Compiler
- Keep `strict: true`. Also prefer `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes` in new projects.
- Do not weaken the config or add `// @ts-ignore` to silence an error. If suppression is truly needed, use `// @ts-expect-error` with a reason.

## Types
- No `any`. Use `unknown` for untrusted input and narrow it; use generics for reusable code.
- Prefer `type` for unions and aliases, `interface` for object shapes meant to be extended.
- Model states as discriminated unions rather than many optional fields:
  `type State = { status: "idle" } | { status: "error"; error: Error } | { status: "ok"; data: Data }`.
- Use `import type { ... }` for type-only imports.
- Avoid enums; prefer string-literal unions or `as const` objects.
- Do not use non-null assertions (`!`) or type assertions (`as`) to bypass checks; narrow instead.

## Boundaries
- Validate external data (API responses, env vars, form input) at the boundary with a schema library such as Zod, and derive the type from the schema.
- Keep types close to where they are used; export only what other modules need.

## Naming and style
- `PascalCase` for types and components, `camelCase` for values and functions, `SCREAMING_SNAKE_CASE` only for true constants.
- No `I` prefix on interfaces, no `T`-prefixed type aliases.
- Prefer named exports over default exports.

## Errors
- Throw `Error` subclasses, never strings. Do not swallow errors with empty `catch`.
- Narrow caught values (`catch (e)` is `unknown`) before reading properties.

## Async
- Always `await` or explicitly handle promises; no floating promises.
- Use `Promise.all` for independent work instead of sequential awaits.
