---
name: nextjs-conventions
description: Next.js App Router conventions for server/client components, data fetching, caching, routing, server actions and metadata. Use when creating or editing pages, layouts, route handlers, server actions or middleware in a Next.js project.
---

# Next.js (App Router) conventions

Check the project's installed Next.js version first; caching defaults and APIs differ between major versions. When unsure about an API, read the docs in `node_modules/next/dist/docs` if present or the official docs for that version rather than guessing.

## Server vs client
- Components are Server Components by default. Add `"use client"` only for state, effects, browser APIs or event handlers, and push it as far down the tree as possible.
- Never import server-only code (DB clients, secrets) into a client component. Mark such modules with `import "server-only"`.
- Pass serializable props from server to client components.

## Data fetching
- Fetch data in Server Components (or route handlers), close to where it is used; avoid client-side `useEffect` fetching for initial data.
- Run independent requests in parallel (`Promise.all`); avoid request waterfalls.
- Be explicit about caching and revalidation for each fetch; do not rely on defaults you have not verified for this version.

## Mutations
- Use Server Actions for form mutations. Treat each one as a public endpoint: authenticate, authorize and validate input (e.g. Zod) inside the action.
- Revalidate the affected paths or tags after a mutation.

## Routing and files
- Use the special files deliberately: `layout.tsx`, `page.tsx`, `loading.tsx`, `error.tsx`, `not-found.tsx`.
- Route handlers (`route.ts`) are for external consumers or webhooks; do not call your own route handler from a Server Component.
- Colocate feature code next to its route using private folders (`_components`) rather than a global dumping ground.

## Metadata and assets
- Export `metadata` or `generateMetadata` per route. Use `next/image` and `next/font`.

## Environment
- Only variables prefixed `NEXT_PUBLIC_` reach the browser; never put secrets in them.
- Validate environment variables once at startup with a schema.
