# Supabase, self-hosted: index

Built by atlas.py from the facts. Don't edit it. Open only the services on your path.

## Clients

- [Your app](services/app.md): uses supabase-js
- [Dashboard user](services/dashboard-user.md): person in the browser
- [SQL client](services/sql-client.md): psql, an ORM, a backend
- [S3 client](services/s3-client.md): aws cli, rclone
- [AI assistant](services/mcp-client.md): MCP client

## Supabase containers

- [Auth](services/auth.md): users, sign-in, tokens
- [Logflare](services/analytics.md): stores and searches logs, optional
- [postgres-meta](services/meta.md): SQL and schema over HTTP
- [PostgREST](services/rest.md): tables as a REST API
- [Realtime](services/realtime.md): live changes over WebSocket
- [Storage](services/storage.md): files, with rules in SQL
- [API gateway](services/api-gw.md): Envoy, the only front door
- [TLS proxy](services/tls-proxy.md): Caddy or nginx, optional
- [Edge Functions](services/functions.md): runs your TypeScript
- [imgproxy](services/imgproxy.md): resizes images
- [Studio](services/studio.md): the dashboard
- [PgBouncer](services/pgbouncer.md): replaces Supavisor, optional
- [Vector](services/vector.md): collects container logs, optional
- [Supavisor](services/supavisor.md): connection pooler

## Data

- [Postgres](services/db.md): everything ends here
- [_supabase database](services/internal-db.md): second database, same container
- [File folder](services/file-volume.md): volumes/storage
- [S3 bucket](services/object-store.md): MinIO or RustFS, optional
- [Function code](services/function-files.md): volumes/functions

## Outside

- [Mail server](services/mail-server.md): your SMTP server
- [Sign-in providers](services/oauth-providers.md): Google, GitHub, Azure and others
- [SMS provider](services/sms-provider.md): Twilio and others
- [OpenAI](services/openai.md): helps to write SQL
- [JSR and npm](services/package-registry.md): packages for functions
- [Your webhook URL](services/webhook-receiver.md): any HTTP address

## Flows

- [The app calls an edge function](flows/edge-function.md): Where does my own code run, and how does it get to the data?
- [A picture is uploaded and shown small](flows/file-upload.md): Who decides about a file, and where do the bytes go?
- [A change shows up live](flows/live-change.md): How does a new row get to everybody who is watching?
- [The app reads a table](flows/query.md): How does supabase.from('todos').select() reach the database?
- [A user signs up](flows/sign-up.md): What happens between the form and the first session?
- [An admin runs SQL in the dashboard](flows/sql-editor.md): Why does the dashboard not use the REST API?

## Proposals, not built

- [Usage limits per API key](flows/usage-limits.md): What if one app sends so many requests that the others get slow?
