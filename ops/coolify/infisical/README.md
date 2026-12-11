# Infisical

Production uses its own PostgreSQL 16.15 and Redis 7.2.17, with the exact existing Infisical v0.167.6 digest. Runtime encryption keys and credentials are preserved privately on the VPS. Redis contains delayed and completed job state and must be transferred after the source app stops; it is not disposable cache.

The initial profile is `data`. Enable `data,app` only after the source app and data stores are stopped and the closed stores have been copied and verified. No concurrent source and target worker fleet is allowed. Cold copies preserve PostgreSQL ownership and Redis AOF state. After target writes, rollback requires transferring the current target stores back while both fleets are stopped.

The private `cf-infisical` network has no published ports. Only the existing ingress and two authorized secret operators may reach port 8080. App egress is limited to its own stores and Kubernetes token review. Public path restrictions, rate limits, hostname and TLS remain on the existing ingress. Kubernetes still provides that edge and token review until those dependencies are explicitly replaced.

Live on Coolify since 11 December 2026, 10:00 UTC. The current profiles are `data,app`.
The original Service ClusterIP is preserved with explicit endpoints, and all 17
secret-sync resources reconciled unchanged secret values. Removing a Service
selector leaves its empty controller EndpointSlice behind; handoff removes only
verified empty slices owned by that exact Service. After an outage, restart the
two existing operator manager containers in place to clear cached connection
failure without changing their pod IPs. Guarded startup and private peer refresh
are enabled; the source workloads remain fenced at zero.
