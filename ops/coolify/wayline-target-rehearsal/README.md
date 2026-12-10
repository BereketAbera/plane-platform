# Wayline target restore rehearsal

Rehearsal only. Production remains on Kubernetes. This is the pinned candidate production topology with a private rehearsal origin, distinct database/broker/object credentials and named volumes, a local mail sink, and outbound traffic blocked. No BetLens or Kerbwise resource is referenced.

Use Coolify 4.7.10 Raw Compose, existing server, predefined network attachment OFF, automatic/preview deployments OFF, no Coolify domains/proxy, runtime COMPOSE_PROFILES=data,app. Leave custom build/start commands empty. Images are pinned and pull_policy is missing. The dedicated production PostgreSQL design is unchanged.

Before every deployment, run the VPS readiness/guard.py. The three precreated internal networks, stable gateway and exact ingress return-path rules must match. Dedicated systemd units provide guarded restart with jobs disabled; Docker restart policy remains no. Do not reboot or restart shared services to test this.

The scheduler uses one CPU, unchanged 300-second startup allowance and 60-second stop grace. Health requires the supervised Celery child to handle SIGTERM and a recent completed scheduling tick. The subclass only writes a local readiness heartbeat after the inherited tick; it does not alter scheduling decisions. Keep worker and scheduler off except during controlled tests, using rehearsal queues and sink-only integrations.

Credentials and TLS keys are VPS-only files, never repository content. Before production, apply only the production package with reviewed egress and monitoring/backup settings during a separately approved window. This rehearsal package cannot perform a production route change.
