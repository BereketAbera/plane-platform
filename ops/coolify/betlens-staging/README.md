# betlens-staging

Pinned existing runtime for Coolify Raw Compose lifecycle management. Environment values stay in Coolify and VPS-only encrypted recovery archives. Existing volumes, bind mounts, networks, ports and service names are preserved. Automatic deploys and preview deployments are disabled.

Use the checkpoint and runtime-parity gates in the migration execution directory before the first deployment. Image IDs require the verified archive or existing image cache; `pull_policy: never` prevents version changes. Maintenance jobs are explicit profiles and do not run on routine deployment.
