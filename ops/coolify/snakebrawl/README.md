# Snakebrawl

Target project: Snakebrawl, environment: production. The two immutable images are
imported from the current Kubernetes runtime and verified by manifest, filesystem
layers and image configuration. This package has not been deployed yet.

Private runtime values remain on the VPS and are supplied through Coolify. The
external cf-snakebrawl network and its scoped ingress, monitoring and public HTTPS
egress rules must exist before deployment. No public Docker ports are published.

The game keeps rooms and connections in memory. Check active connections before
a route handoff and avoid treating a container restart as persistent room recovery.
