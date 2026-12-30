# SQL client

Anything that speaks the Postgres protocol instead of HTTP. It skips the gateway and enters through the connection pooler.

- Where: Clients
- Aliases: psql, Prisma, backend
- Proof: supabase/docker/docker-compose.yml:586-587@e62ad28740

## Sends

- `ports 5432 and 6543` (postgres) to [supavisor](supavisor.md), live. The user name carries the tenant: postgres.your-tenant-id.
  - Proof: `supabase/docker/docker-compose.yml:586-587@e62ad28740`, `supavisor/lib/supavisor/application.ex:67-70@a51e2e3549`, `supavisor/lib/supavisor/handler_helpers.ex:67-79@a51e2e3549`
- `port 6543` (postgres) to [pgbouncer](pgbouncer.md), partial. Only with docker-compose.pgbouncer.yml.
  - Proof: `supabase/docker/docker-compose.pgbouncer.yml:29@e62ad28740`
