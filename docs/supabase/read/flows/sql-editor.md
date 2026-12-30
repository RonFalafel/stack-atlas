# An admin runs SQL in the dashboard

Why does the dashboard not use the REST API?

1. **The admin opens the SQL editor** (dashboard-user > api-gw, `GET / (basic auth)`) The gateway asks for the dashboard's user name and password.
2. **The browser sends the SQL to Studio** (api-gw > studio, `/* (all other paths)`) To Studio's own server side, not to the database.
3. **Studio passes it to postgres-meta** (studio > meta, `POST /query, GET /generators/typescript`) With the connection string, encrypted, in a header.
4. **It runs as postgres** (meta > db, `pg_catalog, and any SQL from the dashboard`) No row level security here. PostgREST could not do this: it knows tables and functions, not free SQL.
