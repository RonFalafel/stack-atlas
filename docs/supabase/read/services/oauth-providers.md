# Sign-in providers

Off until you remove the comment signs in the compose file and add a client id.

- Where: Outside
- Aliases: oauth, google, github, social login
- Proof: supabase/docker/docker-compose.yml:192@e62ad28740

## Gets

- `OAuth code exchange, user info` (http) from [auth](auth.md), partial. Off until you set up a provider.
  - Proof: `auth/internal/api/external_oauth.go:119@7912aac23d`, `auth/internal/api/external_oauth.go:124@7912aac23d`, `supabase/docker/docker-compose.yml:192@e62ad28740`
