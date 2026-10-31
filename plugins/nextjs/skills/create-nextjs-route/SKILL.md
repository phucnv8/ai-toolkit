---
name: create-nextjs-route
description: Scaffold a new Next.js App Router route (page, layout, loading and error states, optional server action or route handler). Use when the user asks to add a page, route, screen or API endpoint in a Next.js project.
---

# Create a Next.js route

1. Confirm the project uses the App Router (an `app/` or `src/app/` directory). If it uses the Pages Router, stop and tell the user this skill does not apply.
2. Ask, or infer from the request: route path, whether it is dynamic (`[id]`), whether it needs auth, and what data it shows.
3. Create under the route folder, only the files that are needed:
   - `page.tsx` as a Server Component that fetches its own data.
   - `loading.tsx` and `error.tsx` when the page fetches data.
   - `not-found.tsx` for dynamic routes that can miss.
   - Client components in `_components/` with `"use client"` only where interactivity requires it.
   - A server action file (`actions.ts`, `"use server"`) for mutations, with authentication, authorization and Zod validation inside each action.
   - `route.ts` only when an external client or webhook needs an HTTP endpoint.
4. Export `metadata` or `generateMetadata`.
5. Follow `nextjs-conventions`, `react-conventions` and `frontend-conventions`.
6. Run lint, typecheck and `next build` (or the project's equivalent). Fix failures.
7. Report the created files and the URL where the route is reachable.
