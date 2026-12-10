# Isolated Wayline restore rehearsal

This package runs only in a separate Coolify Raw Compose Application. Production remains in Kubernetes. Never change production routing with this package.

Prerequisites: the precreated internal network `wayline-rehearsal-20261210` (bridge `wl-rh-1210`, subnet `172.30.60.0/24`), its scoped nftables isolation rules, private generated TLS certificate/key at the declared host paths, and private target environment variables. Keep Coolify predefined network attachment and automatic deployments off. No host port is published and no public domain is configured in Coolify. Tests run on the VPS and connect to the private proxy address on port 8443 while preserving the private origin hostname, Host header and CA verification. For manual access, an operator can create an SSH local forward on their own machine; no VPS listener or DNS change is required. Docker 29 does not allocate the requested published binding when this container is attached only to the internal network.

Every service uses an explicit profile: `init`, `data`, `app`, `jobs`, or `migrate`. Ordinary startup excludes initialization and migrations. Keep workers and beat stopped until the isolated restore and side-effect checks pass. All images match the observed production digests; there is no build or upgrade. Database/broker/S3 credentials are new rehearsal credentials; the original application encryption keys are delivered privately for restored-data compatibility. The application database role is a distinct non-superuser, provisioned before restore.

Restart policy is deliberately `no`: after a host reboot, verify network isolation before manually starting the rehearsal. This prevents a restored application starting while nonpersistent isolation rules are absent. Do not restart the shared VPS to test this.

The private endpoint uses the name `wayline-rehearsal.invalid` and a rehearsal-only CA. Tests explicitly trust that CA; they never disable TLS verification or modify system trust or DNS. Docker DNS resolves only same-network services; external forwarding is pointed to an unavailable loopback resolver and tested to fail.

No production data or secrets belong in this repository. Rehearsal data, credentials, TLS keys and evidence are root-readable under `/srv/wayline-rehearsal-20261210`. Keep an encrypted, verified off-host recovery copy. Do not use Docker prune or remove a volume without identifying this exact rehearsal's resources.

Coolify 4.7.10: leave the custom start command empty and set runtime `COMPOSE_PROFILES=data`, then `data,app`, and briefly `data,app,jobs` only for the controlled job test. Its raw custom-start path executes in the helper but injects host paths. The normal raw Compose startup executes on the host. Preserve the repository so the read-only mail sink can mount `mail-sink.py` as a file-backed config.

All nine pinned images were fully pulled and their image IDs recorded before restore. The existing GHCR credential later returned `denied`. For this rehearsal only, `pull_policy: never` and a supported custom build command that inspects every pinned local image permit offline startup. A missing or changed local image is an error. Restore registry authorization and verify pulls again before any production migration; this is not evidence of current registry recoverability.
