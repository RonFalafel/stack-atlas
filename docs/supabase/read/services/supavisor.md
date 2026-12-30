# Supavisor

Lets many clients share a few database connections. Port 5432 keeps a connection for a whole session, port 6543 lends one per transaction. It is the only way to reach Postgres from outside: the db container opens no port. The app's API calls don't pass here.

- Where: Supabase containers / Connection pooling
- Repo: supavisor
- Runs: supabase/supavisor:2.10.6, ports 5432 and 6543
- Aliases: pooler, supabase-pooler
- Proof: supabase/docker/docker-compose.yml:581@e62ad28740, supavisor/config/runtime.exs:303-305@a51e2e3549

## Gets

- `ports 5432 and 6543` (postgres) from [sql-client](sql-client.md), live. The user name carries the tenant: postgres.your-tenant-id.
  - Proof: `supabase/docker/docker-compose.yml:586-587@e62ad28740`, `supavisor/lib/supavisor/application.ex:67-70@a51e2e3549`, `supavisor/lib/supavisor/handler_helpers.ex:67-79@a51e2e3549`

## Sends

- `db:5432` (postgres) to [db](db.md), live. 
  - Proof: `supavisor/lib/supavisor/db_handler.ex:323@a51e2e3549`, `supabase/docker/volumes/pooler/pooler.exs:11@e62ad28740`
- `pgbouncer.get_auth()` (sql) to [db](db.md), live. Supavisor has no passwords of its own. It asks for the hash of whoever connects.
  - Proof: `supavisor/lib/supavisor/auth_query.ex:107@a51e2e3549`, `supabase/docker/volumes/pooler/pooler.exs:15@e62ad28740`
- `_supavisor.tenants, _supavisor.users` (sql) to [internal-db](internal-db.md), live. 
  - Proof: `supavisor/lib/supavisor/tenants/tenant.ex:11@a51e2e3549`, `supabase/docker/docker-compose.yml:614@e62ad28740`, `supabase/docker/volumes/pooler/pooler.exs:29@e62ad28740`
