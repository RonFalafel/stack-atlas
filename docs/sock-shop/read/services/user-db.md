# user-db

MongoDB with customers, addresses and cards. Three test accounts are part of the image.

- Where: Stores
- Repo: user
- Runs: Kubernetes, 1 pod, no volume
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:852@9dff06fae4, user/docker/user-db/scripts/customer-insert.js:9-18@e1a79e7786

## Gets

- `upsert customers, addresses, cards` (mongodb) from [user](user.md), live. Writes a new account, address or card, and adds its id to the customer. Kubernetes sets a variable named mongo that the code never reads (it wants MONGO_HOST). It works because user-db is the default inside the image.
  - Proof: `user/db/mongodb/mongodb.go:121@e1a79e7786`, `user/db/mongodb/mongodb.go:328@e1a79e7786`, `user/db/mongodb/mongodb.go:384@e1a79e7786`, `user/docker/user/Dockerfile-release:23@e1a79e7786`
- `find customers, addresses, cards` (mongodb) from [user](user.md), live. Finds an account by name for a login, and by id for everything else.
  - Proof: `user/db/mongodb/mongodb.go:206@e1a79e7786`, `user/db/mongodb/mongodb.go:220@e1a79e7786`, `user/db/mongodb/mongodb.go:274@e1a79e7786`

## Sends

- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:86-88@9dff06fae4`
