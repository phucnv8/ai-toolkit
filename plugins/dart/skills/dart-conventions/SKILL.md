---
name: dart-conventions
description: Dart language conventions for null safety, immutability, naming, async code, modern language features and lints. Use when writing or editing .dart files.
---

# Dart conventions

## Lints and formatting
- Follow Effective Dart. Keep `analysis_options.yaml` on `package:flutter_lints` (Flutter) or `package:lints` / `package:very_good_analysis`; do not silence lints globally.
- Run `dart format` and `dart analyze` before finishing; fix every warning.

## Null safety
- Avoid `!` and `late` unless the invariant is guaranteed and commented. Prefer null-aware operators, pattern matching or early returns.
- Make parameters `required` instead of nullable-with-default when the value is mandatory.

## Immutability and types
- Prefer `final` for locals and fields, and `const` constructors and values wherever possible.
- Model data with immutable classes (`final` fields, `copyWith`) or a code-generation package the project already uses (freezed, json_serializable). Do not add one if the project has not adopted it.
- Use `sealed` classes with `switch` expressions for closed state sets; use records for small, ad-hoc tuples.
- Avoid `dynamic`; use `Object?` and narrow it.

## Naming and structure
- `UpperCamelCase` types, `lowerCamelCase` members, `lowercase_with_underscores` files and packages.
- Import with `package:` imports inside `lib/`; use relative imports only within the same feature when the project does so consistently.
- Keep public APIs small; prefix private members with `_`.

## Async
- Return `Future<T>`/`Stream<T>` and always `await` or intentionally `unawaited(...)` futures.
- Catch specific exception types; never swallow errors silently. Throw `Exception` subclasses or `Error` for programmer faults, not strings.
- Cancel `StreamSubscription`s and close `StreamController`s.
