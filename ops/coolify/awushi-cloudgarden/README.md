# awushi-cloudgarden on Coolify

Pinned existing static artifact; no server-side persistent data. Existing ingress and TLS remain in charge. External private network `cf-awushi-cloudgarden` must exist with the reviewed host boundary before deployment. No public ports or default Coolify network.

Host startup must validate the boundary before `docker compose up -d`; restart policy is deliberately `no`. Restore the saved Kubernetes route and resume only this app reconciliation to roll back.
