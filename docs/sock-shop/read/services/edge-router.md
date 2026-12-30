# edge-router

A Traefik proxy that sends everything on port 80 to the front-end. Only the Docker Compose setup has it.

- Where: Sock Shop / Front door
- Repo: edge-router
- Runs: Docker Compose only
- Proof: microservices-demo/deploy/docker-compose/docker-compose.yml:11-15@9dff06fae4, edge-router/traefik.toml:11-22@d3d65f4ff4

## Gets

- `port 80, every path` (http) from [browser](browser.md), partial. On Docker Compose the browser comes in here. The answers go back the same way. Docker Compose only. On Kubernetes the browser reaches the front-end directly.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.yml:14@9dff06fae4`, `edge-router/traefik.toml:7-8@d3d65f4ff4`
- `load test, -h edge-router` (http) from [load-test](load-test.md), partial. On Docker Compose the made-up shoppers come in through the same door as people. The code of the load test is not in these repos, so which pages it opens is not known.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.yml:175@9dff06fae4`

## Sends

- `http://front-end:8079` (http) to [front-end](front-end.md), partial. Passes requests on unchanged, no rules by path. Docker Compose only.
  - Proof: `edge-router/traefik.toml:17@d3d65f4ff4`, `front-end/server.js:55@52dee656f4`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:26-28@9dff06fae4`
