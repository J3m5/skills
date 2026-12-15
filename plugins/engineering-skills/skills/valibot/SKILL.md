---
name: valibot
description: Choose between Valibot schemas and TypeScript guards for external data in packages already using Valibot. Skip packages that use only Zod or another validator.
---

# Valibot

Check the target package's dependencies and existing parsers. Keep a guard
like `isRecord` for a single property lookup or traversal of dynamic JSON.

Prefer a schema when several checks jointly describe an API response,
imported file or stored value. Reuse existing schemas, parse once where the
data enters the application and infer the result type with `v.InferOutput`.

Validate only the fields you consume. If the application edits and saves the
whole document, verify that unknown keys survive the round trip. A plain
`v.object` drops them.
Keep the original document or use a schema that preserves those keys.

Use `v.safeParse` when callers need to handle invalid input locally.
Keep business rules and authorization on the server.
