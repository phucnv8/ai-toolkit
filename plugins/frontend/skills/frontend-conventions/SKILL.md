---
name: frontend-conventions
description: Framework-agnostic web front-end conventions covering accessibility, responsive layout, performance, security and UI states. Use when building or modifying any web UI, page, form, or styling.
---

# Front-end conventions

## Accessibility
- Use semantic HTML first (`button`, `nav`, `main`, `label`, `ul`); add ARIA only when no native element fits.
- Every interactive element must be reachable and operable by keyboard, with a visible focus style.
- Every input has an associated `<label>`; every informative image has meaningful `alt` (decorative: `alt=""`).
- Never convey information by color alone; keep text contrast at WCAG AA or better.

## UI states
- Every async view handles four states explicitly: loading, empty, error, success.
- Errors shown to users are actionable and never leak stack traces or internal ids.
- Disable or debounce submit actions while a request is in flight.

## Layout and styling
- Mobile-first; verify at roughly 360px, 768px and 1280px widths.
- Prefer layout primitives (flex/grid, gap) over magic margins and fixed pixel sizes.
- Use design tokens (colors, spacing, type scale) instead of hard-coded values.

## Performance
- Optimize measured problems, not guesses; check the profiler or Lighthouse before adding memoization or lazy loading.
- Set explicit `width`/`height` (or aspect-ratio) on images and media to avoid layout shift.
- Lazy-load below-the-fold images and heavy, non-critical code.

## Security
- Never inject untrusted strings as HTML; avoid `innerHTML`-style APIs. If unavoidable, sanitize first.
- Do not put secrets or tokens in client bundles, URLs, or `localStorage`.
- Validate on the server even when the client already validates.

## Structure
- Group code by feature (`features/<name>/...`) rather than by file type once a project has more than a few screens.
- Keep presentational components free of data fetching; fetch at the boundary.
