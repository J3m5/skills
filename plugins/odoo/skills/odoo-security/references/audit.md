# Full addon audit

Use the agreed module and revision boundaries. Track coverage by operation
and role, including applicable public, portal, internal and multi-company
contexts. Record inaccessible dependencies and distinguish inspection from
executed tests.

| Area | Evidence to examine |
| --- | --- |
| Access model | Manifest data order, groups, ACLs, record rules, field visibility and company restrictions for each relevant operation |
| ORM | Effective creation values, related and stored computations, relational commands, user and company changes, elevated access and returned records |
| Entry points | Public methods, controller overrides, authentication, verbs, CSRF, accepted parameters and serialized results |
| Persistence | Domains, SQL, file paths and modes, attachment ownership, dynamic field selection |
| Rendering | QWeb, Owl, translation, markup provenance, HTML insertion and sanitization |
| Other inputs | Evaluated expressions, deserialization, shared mutable defaults, secret storage and comparisons |

Follow relevant operations across layers. Treat a pattern match as a lead.
Report confirmed effects and material uncertainty separately.
