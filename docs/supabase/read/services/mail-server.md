# Mail server

Sends the confirmation and reset mails. You have to bring one: the default setting names supabase-mail, a test container that only the dev compose file starts.

- Where: Outside
- Aliases: smtp, supabase-mail, inbucket
- Proof: supabase/docker/.env.example:196@e62ad28740, supabase/docker/dev/docker-compose.dev.yml:22@e62ad28740

## Gets

- `confirmation, magic link, recovery, invite` (smtp) from [auth](auth.md), partial. Fails in a fresh install: SMTP_HOST is supabase-mail, and the default compose file has no such container. Set your own server, or turn on ENABLE_EMAIL_AUTOCONFIRM.
  - Proof: `auth/internal/mailer/mailmeclient/mailmeclient.go:83@7912aac23d`, `auth/internal/api/mail.go:890@7912aac23d`, `supabase/docker/docker-compose.yml:178@e62ad28740`
