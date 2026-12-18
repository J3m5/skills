# Service isolation

Separate the basic checkout from optional services. A local demo should work
without production credentials. When real data is explicitly requested, reject
missing configuration and check access before opening storage. Pass private
settings only to the server process. Inspect generated client output for leaks
using a synthetic marker.

Supervise long-running processes. Keep one-shot provisioning idempotent and
verify the target before writes. For containers check the instance identity,
published address and mounted path. Probe application readiness after initial
redirects or migrations. A listening socket alone cannot prove readiness.

Use two disposable worktrees with distinct state roots and automatic loopback
ports. Start both and verify a change reaches only the intended instance.
For a frontend, confirm HMR without a full reload. For a database, replay the
same operation identifier with different fixture quantities in each instance.
Check that credentials from the peer are rejected. Use separate browser
contexts because cookies can cross ports on the same host.

Stop consumers before backing services. Check whether a shared package
needs a separate build or watcher for HMR.
Stop one instance and verify the peer still works. Restart and check state.
For recovery tests, stop writers and snapshot the data and replay journals
together. Mutate synthetic data, restore offline and replay. Verify the
original balance and event count. Clean up only the test resources.

Separate directories prevent accidental mixing. They do not isolate mutually
untrusted processes running under the same account.
