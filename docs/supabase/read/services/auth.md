# Auth

Signs users up and in, and signs a JWT for each session. It never sees a query: the other services check that JWT themselves, with the same secret from the .env file.

- Where: Supabase containers / App services
- Repo: auth
- Runs: supabase/gotrue:v2.200.0, port 9999
- Aliases: gotrue, supabase-auth
- Proof: supabase/docker/docker-compose.yml:116@e62ad28740, supabase/docker/docker-compose.yml:160@e62ad28740

## Gets

- `POST /signup, POST /token, GET /verify, GET /user` (http) from [api-gw](api-gw.md), live. /auth/v1/ becomes /. The links that come from a mail or from a sign-in provider pass without a key, all else needs one.
  - Proof: `supabase/docker/volumes/api/envoy/cds.yaml:18-19@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:480-485@e62ad28740`, `auth/internal/api/api.go:232@7912aac23d`, `auth/internal/api/api.go:271@7912aac23d`, `auth/internal/api/api.go:273@7912aac23d`
- `GET /authorize, GET /callback` (http) from [api-gw](api-gw.md), partial. Off until you set up a provider.
  - Proof: `supabase/docker/volumes/api/envoy/cds.yaml:18-19@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:93-96@e62ad28740`, `auth/internal/api/api.go:229@7912aac23d`, `auth/internal/api/api.go:213@7912aac23d`
- `GET /.well-known/jwks.json` (http) from [api-gw](api-gw.md), partial. Without GOTRUE_JWT_KEYS there is no public key to give.
  - Proof: `supabase/docker/volumes/api/envoy/cds.yaml:18-19@e62ad28740`, `supabase/docker/volumes/api/envoy/lds.template.yaml:151-154@e62ad28740`, `auth/internal/api/api.go:206@7912aac23d`, `supabase/docker/docker-compose.yml:164@e62ad28740`

## Sends

- `auth.users, auth.identities, auth.sessions, auth.refresh_tokens` (sql) to [db](db.md), live. Its own schema, with its own database user, supabase_auth_admin.
  - Proof: `auth/internal/storage/dial.go:41@7912aac23d`, `auth/internal/api/signup.go:396@7912aac23d`, `supabase/docker/docker-compose.yml:143@e62ad28740`
- `select {hook}(event)` (sql) to [db](db.md), partial. Calls a function of yours in the database, for example to add a claim to each token. Off until you remove the comment signs in the compose file.
  - Proof: `auth/internal/hooks/hookspgfunc/hookspgfunc.go:97@7912aac23d`, `supabase/docker/docker-compose.yml:250@e62ad28740`
- `send_email, send_sms, custom_access_token` (webhook) to [webhook-receiver](webhook-receiver.md), partial. A hook can also be an HTTP address. Then your own code sends the mail or the SMS, for example an edge function. Off until you remove the comment signs in the compose file.
  - Proof: `auth/internal/hooks/hookshttp/hookshttp.go:145-146@7912aac23d`, `supabase/docker/docker-compose.yml:264@e62ad28740`
- `confirmation, magic link, recovery, invite` (smtp) to [mail-server](mail-server.md), partial. Fails in a fresh install: SMTP_HOST is supabase-mail, and the default compose file has no such container. Set your own server, or turn on ENABLE_EMAIL_AUTOCONFIRM.
  - Proof: `auth/internal/mailer/mailmeclient/mailmeclient.go:83@7912aac23d`, `auth/internal/api/mail.go:890@7912aac23d`, `supabase/docker/docker-compose.yml:178@e62ad28740`
- `OAuth code exchange, user info` (http) to [oauth-providers](oauth-providers.md), partial. Off until you set up a provider.
  - Proof: `auth/internal/api/external_oauth.go:119@7912aac23d`, `auth/internal/api/external_oauth.go:124@7912aac23d`, `supabase/docker/docker-compose.yml:192@e62ad28740`
- `POST /Accounts/{sid}/Messages.json` (http) to [sms-provider](sms-provider.md), partial. Off until you set up a provider. The route is Twilio's.
  - Proof: `auth/internal/api/sms_provider/twilio.go:108@7912aac23d`, `supabase/docker/docker-compose.yml:208@e62ad28740`
- `stdout of the container` (docker logs) to [vector](vector.md), partial. Only with docker-compose.logs.yml. vector comes and takes it.
  - Proof: `supabase/docker/volumes/logs/vector.yml:34@e62ad28740`, `supabase/docker/volumes/logs/vector.yml:7@e62ad28740`, `supabase/docker/docker-compose.logs.yml:81@e62ad28740`
