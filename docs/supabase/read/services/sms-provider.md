# SMS provider

Sends one-time codes to a phone. Off by default.

- Where: Outside
- Aliases: twilio, messagebird, vonage
- Proof: supabase/docker/docker-compose.yml:208@e62ad28740, supabase/docker/.env.example:204@e62ad28740

## Gets

- `POST /Accounts/{sid}/Messages.json` (http) from [auth](auth.md), partial. Off until you set up a provider. The route is Twilio's.
  - Proof: `auth/internal/api/sms_provider/twilio.go:108@7912aac23d`, `supabase/docker/docker-compose.yml:208@e62ad28740`
