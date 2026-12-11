# Public edge on Coolify

This package preserves the Kubernetes edge's exact Traefik 3.7.17 image. It uses
VPS-local file-provider configuration, existing certificates and the existing
ACME account. It has no Docker socket or Kubernetes credential. The management
API and metrics are private; only HTTP and HTTPS are eligible for publication.

Defaults bind HTTP/HTTPS to loopback ports 18081/18444 for acceptance testing.
Public ports 80/443 must be assigned only after the old proxy releases them and
the scoped cutover watchdog is armed. Keep the separate Supabase edge on 8443
unchanged during this handoff.

Each network membership is restricted by the VPS edge firewall to the exact HTTP
upstream. Application firewalls must also authorize those precise source/port
pairs before testing. Membership does not grant database or host access.
The primary network is the only outbound route; DNS and ACME destinations are
restricted. Startup and periodic peer refresh must validate network identities,
Compose configuration, firewall state and exclusive public-port ownership.

Private files and ACME state stay on the VPS under
`/srv/coolify-migrations-20261211/private/edge-target/`. Never commit them or copy
them to the operator's Mac. This package alone is not evidence of a completed
migration; consult the timestamped execution report.
