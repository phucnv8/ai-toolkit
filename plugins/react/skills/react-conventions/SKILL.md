---
name: react-conventions
description: React conventions for components, hooks, state placement, effects and testing, valid for any React project. Use when writing or editing React components, hooks, or JSX/TSX.
---

# React conventions

## Components
- Function components only. One exported component per file, file named after it (`UserCard.tsx`).
- Keep components small and composable; extract when a component mixes data access with presentation.
- Prefer composition (`children`, slots) over boolean-prop explosions.
- Type props with an explicit `Props` type; do not use `React.FC`.
- Provide a stable `key` from data identity, never the array index for reorderable lists.

## State
- Keep state as local as possible; lift only when siblings need it.
- Derive values during render instead of mirroring them into state.
- Server data belongs in a data-fetching layer (TanStack Query, SWR, or framework loaders), not hand-rolled `useEffect` + `useState`.
- Use `useReducer` when state transitions are interrelated.

## Effects
- Effects are for synchronizing with external systems only. Do not use them to transform data or react to user events (use event handlers).
- Always list real dependencies; fix the cause rather than disabling the exhaustive-deps lint.
- Clean up subscriptions, timers and listeners in the effect's return function.

## Performance
- Do not add `useMemo`, `useCallback` or `memo` by default; add them only to fix a measured problem or to keep a referentially stable dependency.

## Custom hooks
- Name with `use`; one responsibility each; return a stable shape (object for many values, tuple for two).

## Testing
- Test behavior through the DOM with Testing Library, querying by role and label, not by class or test-id unless unavoidable.
- Prefer user-event over fireEvent. Mock network at the boundary (MSW), not internal modules.
