---
name: fix-type-errors
description: Diagnose and fix TypeScript compiler errors at the root cause without weakening types. Use when `tsc` or the editor reports type errors, or the user asks to fix typing issues.
---

# Fix type errors

1. Run the project's type check (look for a `typecheck` script in `package.json`; otherwise `npx tsc --noEmit`).
2. Group errors by root cause. One wrong type often produces dozens of downstream errors; fix the source first, then re-run.
3. For each cause, prefer in this order:
   1. Correct the type or signature that is actually wrong.
   2. Narrow with a type guard, discriminated union, or `satisfies`.
   3. Validate the data with a schema if it comes from outside the program.
4. Do not use `any`, `as unknown as T`, `!`, or `@ts-ignore` to make errors disappear. If a suppression is the only option, use `@ts-expect-error` with a one-line reason and tell the user.
5. Re-run the type check until it is clean, then run the project's tests if they exist.
6. Summarize what was wrong and what changed, listing any suppression you had to add.
