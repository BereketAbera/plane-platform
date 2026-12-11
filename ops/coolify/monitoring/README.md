# Monitoring on Coolify

The pinned stack is live after the verified Contabo handoff on 11 December 2026
at 11:07:44 UTC. Both `shadow` and `logs` profiles are enabled; `shadow` is the
historical profile name for the core services. Alertmanager now uses the original
live receiver configuration. The local receiver was used only for test alerts.
The source collectors and writers are stopped. All 26 dashboards and historical
metrics/log samples matched, with 10 healthy containers and 38 healthy scrapes.

All services use the external private-address `cf-monitoring` network. No ports
are published. The VPS-scoped firewall allows only enumerated metrics, the existing
read-only Kubernetes identities, and ingress to Grafana. Host service management,
short-lived identity renewal, and firewall refresh are recorded separately in the
VPS migration runbook. The temporary Kubernetes discovery dependency must be removed
before Kubernetes retirement.

Prometheus has filtered metrics-only memberships on the Snakebrawl, Frameflow and
Wayline data networks. The PostgreSQL and Redis exporters can reach only their
designated dedicated Wayline stores. Silo's metrics JWT lasts one hour and is
renewed with the existing identity refresh; root credentials are not mounted into
Prometheus. Boundary refresh services are ordered with `Wants` in app units so
stopping a refresh service does not propagate a stop to application services.

Persistent volumes hold Grafana and its search index, Prometheus, Loki,
Alertmanager silences/notification state, and Alloy positions. Preserve Grafana's
source emptyDir and Alloy's source positions before removing their pods. Do not
open the new Grafana to writes before verified data parity. A rollback after
accepted writes must transfer the current target state back before reopening.

Private configuration and existing credentials stay on the VPS under
`/srv/coolify-migrations-20261211/private/monitoring-target/`; they are not committed.
The runtime health probe is built from `monitor-health.go` with Go for Linux/amd64,
CGO disabled, and mounted read-only from the VPS. Its SHA-256 is
`3741c2d20d6a1763a3351dcc3d855c9d166fb3e60c4acb42a1873986693f960f`.

See the timestamped execution report for current status and remaining Kubernetes
dependencies. Monitoring archives are not retained under the owner's
BetLens-only backup policy.
