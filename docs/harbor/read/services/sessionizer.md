# sessionizer

Turns events into visits.

- Where: Harbor platform / Data and learning
- Repo: stream-jobs
- Proof: stream-jobs/deploy/service.yaml:12@0123abc

## Gets

- `events.clean.v2` (kafka) from [stream-enricher](stream-enricher.md), live. 
  - Proof: `stream-jobs/src/sessionizer.txt:17@0123abc`

## Sends

- `events.visits.v1` (kafka) to [lake-loader](lake-loader.md), live. 
  - Proof: `stream-jobs/src/lake-loader.txt:68@0123abc`
- `events.visits.v1` (kafka) to [experiments](experiments.md), live. 
  - Proof: `stream-jobs/src/experiments.txt:85@0123abc`
- `events.visits.v1` (kafka) to [recommendations](recommendations.md), live. 
  - Proof: `stream-jobs/src/recommendations.txt:102@0123abc`
