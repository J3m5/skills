# Playwright Test suite design

## Can the tests share an account?

Imagine two tests running simultaneously. If one changes what the other
can observe (preferences, permissions, a cart or a revoked session), separate
their accounts or provision independent data. A server-side session alone
does not require a separate account per worker. For compatible read-only
tests, a setup project can save reusable authentication state. Keep it
out of version control and published artifacts.

For tests that mutate account state, a worker-scoped fixture can lease an
account. Reset shared data between tests in the same worker. When a worker
restarts, its `parallelIndex` stays stable and its `workerIndex` changes.
A slot number alone can collide across simultaneous runs or shards. Scope
leases accordingly and handle state left by a failed attempt.

For two roles in one scenario, create a browser context per identity with
its own storage state. Two pages in one context share cookies. Close the
contexts when done.

## Why does the suite fail only under load?

Compare the same failing selection with one worker and normal concurrency.
A serial pass is a clue. Check for shared data collisions and measure
backend saturation before changing timeouts.

Separate setup and provisioning time from test execution. Check which
projects depend on each setup and which CI jobs run concurrently. Use a
project dependency when another project needs its result or must wait for
it. If setup runs repeatedly, identify what can actually be reused across
browsers and roles before sharing it.

See [authentication](https://playwright.dev/docs/auth),
[parallelism](https://playwright.dev/docs/test-parallel) and
[project dependencies](https://playwright.dev/docs/test-projects#dependencies).
