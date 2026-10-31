---
name: create-react-component
description: Scaffold a new React component with props type, tests and optional story, following project conventions. Use when the user asks to create, add or scaffold a React component.
---

# Create a React component

1. Inspect the project first: language (TS or JS), styling approach (CSS Modules, Tailwind, styled-components...), test runner, and where similar components live. Match what exists; do not introduce a new pattern.
2. Decide placement: shared UI goes in the project's shared components folder; feature-specific components go inside that feature's folder.
3. Create, using the project's naming style:
   - `ComponentName.tsx` with an explicit `Props` type and a named export.
   - Styling file only if the project uses one per component.
   - `ComponentName.test.tsx` covering render, one interaction, and the main edge state.
   - A story file only if the project already uses Storybook.
4. Make it accessible by default: semantic elements, labels, keyboard operability.
5. Follow the `react-conventions` skill (and `frontend-conventions`) for the code itself.
6. Run the project's lint, typecheck and the new test; fix failures before reporting done.
7. Report the files created and how to use the component with a short usage example.
