# Wayline production

Prepared dedicated production stack. Its data volumes are new and never shared with rehearsals, demos or staging. Backend includes the verified page-history fix; other image digests are unchanged. Initial profiles must be data only; enable app/jobs only after the frozen handoff and source-fleet fencing.

Uses the existing external ingress and private ingress/app/data networks. No public ports or automatic deployment. Runtime credentials and TLS verification material stay on the VPS.

The production networks use 172.30.75.0/24, 172.30.76.0/24 and 172.30.77.0/24 to avoid overlapping retained rehearsal networks. The private TLS self-call proxy preserves the real hostname and certificate verification for API object-copy URLs. It uses the existing VPS certificate, has no published port, and requires its scoped renewal sync while cert-manager remains the certificate source. SMTP is unconfigured and no active webhook exists in the current source; Internet egress remains denied.
