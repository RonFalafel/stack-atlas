# _supabase database

A second database in the db container, for what users should not see: the pooler's settings (_supavisor) and the logs (_analytics).

- Where: Data
- Aliases: _supabase, _analytics, _supavisor
- Proof: supabase/docker/volumes/db/_supabase.sql:3@e62ad28740, supabase/docker/volumes/db/logs.sql:4@e62ad28740, supabase/docker/volumes/db/pooler.sql:4@e62ad28740

## Gets

- `_analytics.log_events_{source token}` (sql) from [analytics](analytics.md), partial. Only with docker-compose.logs.yml. BigQuery can take its place.
  - Proof: `logflare/lib/logflare/backends/adaptor/postgres_adaptor/pg_repo.ex:103@c2868618d8`, `logflare/lib/logflare/backends/adaptor/postgres_adaptor/pg_repo.ex:50@c2868618d8`, `supabase/docker/docker-compose.logs.yml:64@e62ad28740`, `supabase/docker/docker-compose.logs.yml:43@e62ad28740`
- `_supavisor.tenants, _supavisor.users` (sql) from [supavisor](supavisor.md), live. 
  - Proof: `supavisor/lib/supavisor/tenants/tenant.ex:11@a51e2e3549`, `supabase/docker/docker-compose.yml:614@e62ad28740`, `supabase/docker/volumes/pooler/pooler.exs:29@e62ad28740`
