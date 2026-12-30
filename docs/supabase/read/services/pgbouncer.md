# PgBouncer

A smaller pooler. Its compose file removes Supavisor and takes over port 6543, in transaction mode only.

- Where: Supabase containers / Connection pooling
- Runs: only with docker-compose.pgbouncer.yml
- Aliases: supabase-pgbouncer
- Proof: supabase/docker/docker-compose.pgbouncer.yml:14@e62ad28740, supabase/docker/docker-compose.pgbouncer.yml:24@e62ad28740

## Gets

- `port 6543` (postgres) from [sql-client](sql-client.md), partial. Only with docker-compose.pgbouncer.yml.
  - Proof: `supabase/docker/docker-compose.pgbouncer.yml:29@e62ad28740`

## Sends

- `db:5432` (postgres) to [db](db.md), partial. Only with docker-compose.pgbouncer.yml.
  - Proof: `supabase/docker/docker-compose.pgbouncer.yml:44@e62ad28740`
