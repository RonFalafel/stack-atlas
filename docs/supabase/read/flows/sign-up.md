# A user signs up

What happens between the form and the first session?

1. **The user sends the form** (app > api-gw, `POST /auth/v1/signup, POST /auth/v1/token, GET /auth/v1/verify, GET /auth/v1/user`) supabase.auth.signUp() with a mail address and a password.
2. **The gateway passes it on** (api-gw > auth, `POST /signup, POST /token, GET /verify, GET /user`) 
3. **Auth saves the user** (auth > db, `auth.users, auth.identities, auth.sessions, auth.refresh_tokens`) A row in auth.users, not confirmed yet.
4. **Auth sends a mail** (auth > mail-server, `confirmation, magic link, recovery, invite`) With a link to /auth/v1/verify. A fresh install has no mail server, so this step fails until you set one.
5. **The user opens the link** (app > api-gw, `POST /auth/v1/signup, POST /auth/v1/token, GET /auth/v1/verify, GET /auth/v1/user`) It needs no API key: the token in the link is enough.
6. **Auth confirms the address** (api-gw > auth, `POST /signup, POST /token, GET /verify, GET /user`) It sends the browser back to your app, with a session.
