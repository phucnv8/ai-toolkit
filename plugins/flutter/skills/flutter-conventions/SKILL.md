---
name: flutter-conventions
description: Flutter conventions for widgets, build performance, async-gap safety, theming, lists, resource disposal and testing. Use when creating or editing Flutter widgets, screens or app structure.
---

# Flutter conventions

## Widgets
- Prefer small `StatelessWidget` classes over helper methods that return widgets; classes get their own rebuild boundary and can be `const`.
- Use `const` constructors and `const` widget instances wherever possible.
- Keep `build()` pure and cheap: no I/O, no mutation, no object creation that belongs in `initState` or a provider.
- Use `StatefulWidget` only for local ephemeral state (controllers, focus, animation); everything else belongs to the project's chosen state-management solution. Check which one the project already uses and follow it; do not introduce another.

## Async and lifecycle
- After any `await` in a `State`, check `if (!mounted) return;` before using `context`.
- Dispose every `TextEditingController`, `FocusNode`, `AnimationController`, `ScrollController` and subscription in `dispose()`.

## Layout and UI
- Take colors, text styles and spacing from `Theme.of(context)` and shared design tokens; no hard-coded colors in screens.
- Make layouts adaptive: use `LayoutBuilder`/`MediaQuery` and avoid fixed sizes that overflow on small screens or large text scales.
- Use `ListView.builder` (or slivers) for long or unbounded lists; give list items stable `Key`s when they can reorder.
- Add `Semantics`/tooltips for icon-only buttons; honor text scaling.

## Structure
- Organize by feature (`lib/features/<name>/{data,domain,presentation}`) once the app has several screens; keep UI free of direct networking and storage calls.
- Keep platform-specific code behind an interface.

## Testing
- Widget-test behavior with `testWidgets`, finding by text, type or `Key`, and `pumpAndSettle` only when animations are expected.
- Use golden tests sparingly for stable, design-critical widgets.
- Follow the `dart-testing` skill for non-widget logic.
- Follow `flutter-test-conventions` for the full set of test rules.

## Before finishing
- Run `dart format`, `flutter analyze` and `flutter test`.
