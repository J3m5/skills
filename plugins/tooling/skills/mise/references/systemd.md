# Schedule a Linux user task

For recurring work, check the [systemd unit schema](https://mise.jdx.dev/bootstrap/systemd.html)
and `mise bootstrap linux systemd-units --help` before writing unit files
or a polling loop. With mise 2026.12.18, systemd schedules the work and
mise declares the user units. Check for an existing timer or cron entry.

In a trusted fixture with an audit task, substitute absolute paths to mise
and the project. The user manager has its own environment. The command
uses systemd syntax and receives no interactive shell activation.

```toml
[bootstrap.linux.systemd.units.audit]
type = "oneshot"
exec_start = "/usr/bin/mise -C /srv/example run audit"
start = false
wanted_by = []

[bootstrap.linux.systemd.units.audit-timer]
on_calendar = "*:0/5"
unit = "audit"
```

Inspect all loaded units and the proposed changes before installation.

```sh
mise bootstrap linux systemd-units status --json
mise bootstrap linux systemd-units apply --dry-run
```

Check `systemd.available` in the JSON. If false, report the preview as
skipped. A missing `systemctl` can give an empty dry run with exit 0.
For a fresh project, require both `dev.mise.audit.service` and
`dev.mise.audit-timer.timer` in the plan. Only the timer should be
enabled and started. A preview can work without a reachable user bus.

Check the five-minute schedule and the timer's target. Keep the service
stopped and disabled on install so the timer triggers it. Add
`persistent = true` only for requested catch-up after missed calendar
runs, which can fire immediately on activation. A preview should leave
the unit directory and task output untouched. Real activation requires
a reachable user manager. Verify the installed timer and an actual run
separately when requested.
