# The app reads a table

How does supabase.from('todos').select() reach the database?

1. **The app signs in** (app > api-gw, `POST /auth/v1/signup, POST /auth/v1/token, GET /auth/v1/verify, GET /auth/v1/user`) supabase-js sends the password once and keeps the JWT that comes back.
2. **The gateway lets it through** (api-gw > auth, `POST /signup, POST /token, GET /verify, GET /user`) The API key is right, so /auth/v1/token becomes /token.
3. **Auth checks the password** (auth > db, `auth.users, auth.identities, auth.sessions, auth.refresh_tokens`) It reads auth.users and writes a new session. The answer is a JWT, signed with the secret that all services share.
4. **The app asks for its rows** (app > api-gw, `GET /rest/v1/{table}, POST /rest/v1/{table}, POST /rest/v1/rpc/{function}`) The filters are in the URL, the JWT is in the Authorization header.
5. **The gateway checks the key again** (api-gw > rest, `GET /{table}, POST /{table}, POST /rpc/{function}`) It does not look into the JWT. That is PostgREST's job.
6. **PostgREST becomes the user** (rest > db, `one transaction: set role and claims, then the query`) It checks the JWT, switches to the role authenticated, and runs one SELECT. Row level security leaves only the rows of this user.
