# Coolify project organization

Use one project per application, with its actual production, staging or rehearsal
environments inside it. Only owner-confirmed disposable demos belong in Demos.
Do not create hypothetical staging or development deployments.

Current live resources:

| Project | Environment | Resource |
| --- | --- | --- |
| Rillmark | production | Web |
| Awushi Cloudgarden | production | Web |
| BetLens | staging | BetLens staging |
| Demos | demo | Kerbwise |
| Wayline | restore-rehearsal | Existing isolated source and target rehearsal stacks |
| Wayline | production | Dedicated PostgreSQL, objects, queues and application fleet |
| Snakebrawl | production | Arena and web |
| Infisical | production | Dedicated PostgreSQL, persistent Redis and secret service |
| Frameflow | production | SQLite, dedicated Hatchet PostgreSQL, media and processing fleet |
| Monitoring | production | Grafana, Prometheus, Loki, Alertmanager, Alloy and exporters |

Wayline production now runs on Coolify with dedicated PostgreSQL and isolated
credentials, queues, objects and networks. A project/environment move changes organization; it does
not provide network or database isolation. Review project/environment shared
variable references before moving an existing resource.

Monitoring is live in its own project. Edge is being prepared independently; public ingress
still uses Kubernetes until its guarded handoff. The obsolete VPS migrations project is now Demos;
do not reuse it as a default target for new migrations.
