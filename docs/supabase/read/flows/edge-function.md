# The app calls an edge function

Where does my own code run, and how does it get to the data?

1. **The app calls the function hello** (app > api-gw, `POST /functions/v1/{function}`) supabase.functions.invoke('hello')
2. **The main function gets it** (api-gw > functions, `POST /{function}`) It checks the JWT if FUNCTIONS_VERIFY_JWT is on.
3. **It loads the code** (function-files > functions, `/home/deno/functions/{function}`) From the folder with the same name, into a worker with 256 MB.
4. **It downloads the packages** (functions > package-registry, `GET jsr.io, GET registry.npmjs.org`) Only the first time. After that they are in a Docker volume.
5. **The function asks for data** (functions > api-gw, `SUPABASE_URL: /rest/v1, /auth/v1, /storage/v1`) With supabase-js again, so it goes in through the front door like everybody else.
6. **A normal table query** (api-gw > rest, `GET /{table}, POST /{table}, POST /rpc/{function}`) 
7. **The rules hold here too** (rest > db, `one transaction: set role and claims, then the query`) With the user's JWT the function sees the user's rows. With the service role key it sees all.
