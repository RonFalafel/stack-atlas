# Your webhook URL

The address that a database webhook or an Auth hook calls. It can also be one of your own edge functions.

- Where: Outside
- Proof: supabase/docker/volumes/db/webhooks.sql:28@e62ad28740

## Gets

- `send_email, send_sms, custom_access_token` (webhook) from [auth](auth.md), partial. A hook can also be an HTTP address. Then your own code sends the mail or the SMS, for example an edge function. Off until you remove the comment signs in the compose file.
  - Proof: `auth/internal/hooks/hookshttp/hookshttp.go:145-146@7912aac23d`, `supabase/docker/docker-compose.yml:264@e62ad28740`
- `supabase_functions.http_request()` (webhook) from [db](db.md), partial. A trigger on your table. The pg_net extension sends the request, and the trigger gets only a request id back, not the answer. Only for tables where you create a webhook.
  - Proof: `supabase/docker/volumes/db/webhooks.sql:69@e62ad28740`, `supabase/docker/volumes/db/webhooks.sql:77-81@e62ad28740`, `supabase/docker/volumes/db/webhooks.sql:84@e62ad28740`
