---
name: valibot
description: Choose between Valibot schemas and TypeScript guards for external data in packages already using Valibot. Skip packages that use only Zod or another validator.
---

# Valibot

Reuse an existing schema with `v.is(schema, input)` to narrow the original
input. Use `v.safeParse` when you need parsed output, including transformations,
or validation issues.

Keep simple guards for distinct semantics or to avoid traversing an object.
In Valibot 1.5.0, `v.record(v.string(), v.unknown())` accepts arrays and
visits entries. An `isRecord` guard can exclude arrays without reading values.

Prefer a schema when several checks describe one external structure. Parse
once at the boundary and infer the output type with `v.InferOutput`.

Validate only consumed fields. Plain `v.object` strips unknown keys from
parsed output. When editing documents, keep the original or use a schema
that preserves extra keys. Test the round trip.

Keep business rules and authorization on the server.
