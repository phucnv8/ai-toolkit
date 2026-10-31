---
name: review-ui-change
description: Review a UI change against accessibility, responsive, state-handling and security checklists. Use when asked to review, self-check or polish a page, component or form before merging.
---

# Review a UI change

1. Identify the changed UI files from the diff (`git diff` or the files the user names).
2. For each changed screen or component, check:
   - **A11y**: semantic elements, labels, keyboard path, focus visibility, contrast, alt text.
   - **States**: loading, empty, error and success are all handled.
   - **Responsive**: no horizontal scroll at 360px; touch targets are at least 44px.
   - **Security**: no unsanitized HTML, no secrets in client code.
   - **Performance**: no obviously large unoptimized assets or avoidable re-renders.
3. Report findings grouped by severity (blocker, should-fix, nit), each with `file:line` and a concrete fix.
4. If nothing is wrong in a category, say so in one line rather than padding the report.

Follow the rules in the `frontend-conventions` skill when judging what counts as a violation.
