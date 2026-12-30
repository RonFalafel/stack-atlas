# shipping-worker

A container that queue-master once started for each parcel. All it did was ping rabbitmq for 40 seconds.

- Where: Sock Shop / Delivery
- Repo: queue-master
- Runs: Nowhere any more
- Proof: queue-master/src/main/java/works/weave/socks/queuemaster/DockerSpawner.java:23@7dc33721c7, queue-master/src/main/java/works/weave/socks/queuemaster/ShippingTaskHandler.java:15-16@7dc33721c7

## Gets

- `docker run weaveworksdemos/worker` (docker) from [queue-master](queue-master.md), off. One container per parcel, over the Docker socket. The two calls are commented out. The Compose file still gives queue-master the Docker socket, which it no longer needs.
  - Proof: `queue-master/src/main/java/works/weave/socks/queuemaster/DockerSpawner.java:47-49@7dc33721c7`, `queue-master/src/main/java/works/weave/socks/queuemaster/ShippingTaskHandler.java:15-16@7dc33721c7`
