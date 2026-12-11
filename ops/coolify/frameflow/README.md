# Frameflow

Exact current backend/web, Hatchet, PostgreSQL and Silo image digests. Production credentials and Hatchet encryption material stay on the VPS. PostgreSQL is dedicated to Hatchet; application records remain in SQLite and media remains in this app's Silo volume.

Initial profiles: `data,edge`. Enable `data,edge,app,jobs` only after the source routes are in maintenance, cron jobs are suspended, the worker has drained, and all source writers are stopped. Preserve Hatchet's database queues and signing keys together. Copy the closed SQLite, PostgreSQL and Silo stores with ownership and verify full parity before opening writes. Reverse transfer of current target stores is required for rollback after accepted writes.

The private `cf-frameflow` network publishes no ports. Its role-specific firewall permits only existing ingress/monitoring peers and the documented internal dependencies. Existing upload route restrictions, login throttling, hostname and TLS stay in place. The two maintenance roles are scheduled separately with scoped systemd timers and never included in the live profiles.

Scratch uses a private disposable Docker volume and is cleared by the existing worker startup. Docker does not provide the former Kubernetes emptyDir size limit on this filesystem; host disk monitoring remains required. Worker CPU and memory limits and its ten-minute graceful drain are preserved.

Live on Coolify since 11 December 2026, 10:10 UTC, after a 466-second maintenance
window. Current profiles are `data,edge,app,jobs`. The original 18 videos and
media hashes matched, all 793 PostgreSQL tables and 39 SQLite rows passed parity,
and a valid 720p synthetic video passed upload, processing, playback, duplicate
completion and deletion. Source workloads and schedules are fenced. Guarded
startup and equivalent cleanup/reconcile timers are enabled.
