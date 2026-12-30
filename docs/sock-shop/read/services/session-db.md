# session-db

Redis with the sessions of the front-end. Only on Kubernetes.

- Where: Stores
- Repo: microservices-demo
- Runs: Kubernetes, 1 pod
- Proof: microservices-demo/deploy/kubernetes/complete-demo.yaml:657@9dff06fae4

## Gets

- `express-session, cookie md.sid` (redis) from [front-end](front-end.md), live. Keeps which customer belongs to a session, so that any front-end pod can answer. Only on Kubernetes. The Compose file doesn't set SESSION_REDIS, so there the sessions live in the front-end's memory. Read back on every request.
  - Proof: `front-end/server.js:22-25@52dee656f4`, `front-end/config.js:16@52dee656f4`, `microservices-demo/deploy/kubernetes/complete-demo.yaml:279-280@9dff06fae4`
