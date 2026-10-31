---
name: scaffold-flutter-feature
description: Scaffold a new Flutter feature (screen, state, data layer and tests) following the project's existing architecture and state management. Use when the user asks to add a feature, screen or flow to a Flutter app.
---

# Scaffold a Flutter feature

1. Study the project before writing anything:
   - Folder layout (feature-first or layer-first) and how an existing feature is organized.
   - State management in use (check `pubspec.yaml`: Riverpod, Bloc/Cubit, Provider, GetX, ...). Use the same one; if the project has none yet, ask the user which to adopt.
   - Routing (go_router, auto_route, Navigator), networking (dio, http) and DI approach.
2. Pick the closest existing feature and mirror its structure and naming. Do not invent a new architecture.
3. Create only what the feature needs:
   - Presentation: screen widget plus small sub-widgets, wired into the router.
   - State: the notifier/bloc/cubit with explicit loading, error, empty and data states.
   - Domain/data: models, repository interface and implementation, remote/local data source.
   - Tests: unit tests for state and repository, a widget test for the screen's main flow.
4. Follow `flutter-conventions` and `dart-conventions`. Respect the `mounted` check after awaits and dispose resources.
5. Run `dart format`, `flutter analyze` and `flutter test`; fix failures.
6. Report the files created, the route to reach the screen, and any follow-ups (assets, permissions, localization strings).
