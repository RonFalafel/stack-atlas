# A change shows up live

How does a new row get to everybody who is watching?

1. **Ada's app starts to listen** (app > api-gw, `GET /realtime/v1/websocket (phx_join)`) It opens a WebSocket and joins a channel for the table todos.
2. **The socket reaches Realtime** (api-gw > realtime, `GET /socket/websocket (phx_join)`) The gateway puts the tenant's name into the host header.
3. **Realtime writes down who listens** (realtime > db, `realtime.subscription`) The table, the filter, and the claims of Ada's JWT.
4. **Bob adds a row** (rest > db, `one transaction: set role and claims, then the query`) His app does a normal insert. PostgREST knows nothing about Ada.
5. **Realtime asks what is new** (realtime > db, `realtime.list_changes()`) Every 100 ms. The database compares each new row with the rights of each listener, and the answer has the row and who may see it.
6. **Only those who may see it** (realtime > api-gw, `postgres_changes, broadcast, presence_diff`) The list of subscription ids says which sockets get the row.
7. **The row appears in Ada's app** (api-gw > app, `postgres_changes, broadcast, presence_diff`)
