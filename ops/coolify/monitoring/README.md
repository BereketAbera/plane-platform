# Monitoring on Coolify

The pinned stack is prepared for the Contabo migration. Initial deployment uses
the `shadow` profile: read-only scrapes, private Grafana, and Alertmanager routed
only to the local test receiver. The existing Kubernetes stack remains live until
the guarded data handoff. The `logs` profile starts Alloy only after the source
collector stops, preserving positions and avoiding two collectors.

All services use the external private-address `cf-monitoring` network. No ports
are published. The VPS-scoped firewall allows only enumerated metrics, the existing
read-only Kubernetes identities, and ingress to Grafana. Host service management,
short-lived identity renewal, and firewall refresh are recorded separately in the
VPS migration runbook. The temporary Kubernetes discovery dependency must be removed
before Kubernetes retirement.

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

This package is not evidence of a completed handoff; see the timestamped execution
report for live status. Monitoring archives are not retained under the owner's
BetLens-only backup policy.
