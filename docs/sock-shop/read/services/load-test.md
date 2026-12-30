# load test

Runs made-up shoppers against the shop all day, so that the graphs move.

- Where: Shoppers
- Repo: microservices-demo
- Runs: Docker Compose, or 2 pods from its own Kubernetes file
- Aliases: user-sim, locust
- Proof: microservices-demo/deploy/docker-compose/docker-compose.yml:169-175@9dff06fae4, microservices-demo/deploy/kubernetes/manifests-loadtest/loadtest-dep.yaml:26@9dff06fae4

## Sends

- `load test, -h edge-router` (http) to [edge-router](edge-router.md), partial. On Docker Compose the made-up shoppers come in through the same door as people. The code of the load test is not in these repos, so which pages it opens is not known.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.yml:175@9dff06fae4`
- `locust --host front-end.sock-shop` (http) to [front-end](front-end.md), partial. The same, on Kubernetes. An extra Kubernetes file, off by default in the Helm chart. Which pages it opens is not known.
  - Proof: `microservices-demo/deploy/kubernetes/manifests-loadtest/loadtest-dep.yaml:28@9dff06fae4`
- `logging driver fluentd` (logs) to [fluentd](fluentd.md), partial. Everything the container prints. Only with the logging add-on.
  - Proof: `microservices-demo/deploy/docker-compose/docker-compose.logging.yml:91-93@9dff06fae4`
