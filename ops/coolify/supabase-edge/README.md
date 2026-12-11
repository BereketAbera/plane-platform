# Supabase edge

Pinned existing Traefik for BetLens staging and the Kerbwise demo on port 8443. Configuration, access headers and TLS keys remain only on the VPS under `/opt/supabase/edge`. The existing Docker network, container name and address remain fixed. `SUPABASE_EDGE_BIND` and `SUPABASE_EDGE_PORT` select the approved public binding after loopback preview verification. No application data is stored in this proxy.
